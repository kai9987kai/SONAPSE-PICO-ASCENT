"""PTRC cross-runtime traces (format shared with sonapse-pico-c99, see docs/RUNTIME_INTEROPERABILITY.md).

    header  "<4sIII"  b"PTRC", n_episodes, in_dim, out_dim
    episode "<III"    seed, n_steps, success
    step    f32[in_dim] observation, f32[out_dim] logits, u32 action

Commands
    python -m ascent.runtime.ptrc gen     <model> <out.bin> [--episodes 50] [--seed0 2000000]
    python -m ascent.runtime.ptrc verify  <model> <trace.bin> [--runtime py|js|c] [--mode M] [--lazy-bias]
    python -m ascent.runtime.ptrc interop                         full matrix -> evidence/metrics/runtime_interop.json

The generator plays clean GridWorld episodes (seeds seed0..seed0+n-1, default TEST0 = 2,000,000, the seeds
sonapse-pico-c99 used for its 2,287-action ASCENT benchmark) with the NumPy reference policy (src/ascent/policy.py).
Verification feeds each recorded observation to a runtime and compares action (exact) and logits (|d| < tol).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import struct
import subprocess
import sys
import time

import numpy as np

from .. import splits
from ..env import TEST0, GridWorld
from ..policy import GRUAgent

ROOT = splits.ROOT
FIXTURES = os.path.join(ROOT, "runtimes", "c99", "vendor", "fixtures")
TRACES = os.path.join(ROOT, "evidence", "traces")
TOL = 1e-5  # sonapse-pico-c99 default; not loosened


def write(path, episodes, in_dim, out_dim):
    with open(path, "wb") as f:
        f.write(struct.pack("<4sIII", b"PTRC", len(episodes), in_dim, out_dim))
        for seed, steps, success in episodes:
            f.write(struct.pack("<III", seed, len(steps), int(bool(success))))
            for obs, logits, act in steps:
                f.write(np.asarray(obs, "<f4").tobytes())
                f.write(np.asarray(logits, "<f4").tobytes())
                f.write(struct.pack("<I", int(act)))


def read(path):
    data = open(path, "rb").read()
    magic, n, i, o = struct.unpack_from("<4sIII", data, 0)
    if magic != b"PTRC":
        raise ValueError("not a PTRC trace")
    off, eps = 16, []
    sb = 4 * (i + o) + 4
    for _ in range(n):
        if off + 12 > len(data):
            raise ValueError("truncated trace")
        seed, ns, succ = struct.unpack_from("<III", data, off)
        off += 12
        if off + ns * sb > len(data):
            raise ValueError("truncated trace")
        blk = np.frombuffer(data, np.uint8, ns * sb, off).reshape(ns, sb)
        obs = blk[:, :4 * i].copy().view("<f4").reshape(ns, i)
        lg = blk[:, 4 * i:4 * (i + o)].copy().view("<f4").reshape(ns, o)
        act = blk[:, 4 * (i + o):].copy().view("<u4").reshape(ns)
        eps.append({"seed": seed, "success": bool(succ), "obs": obs, "logits": lg, "act": act})
        off += ns * sb
    if off != len(data):
        raise ValueError("trailing bytes in trace")
    return {"in_dim": i, "out_dim": o, "episodes": eps}


def gen(model, out, episodes=50, seed0=TEST0):
    ag = GRUAgent.from_file(model)
    eps = []
    for k in range(episodes):
        env = GridWorld(seed0 + k)
        ag.reset(1)
        steps = []
        while not env.done:
            obs = np.asarray(env.obs(), np.float32)
            a = int(ag.step(obs)[0])
            steps.append((obs, np.asarray(ag.logits[0], np.float32), a))
            env.step(a)
        eps.append((seed0 + k, steps, env.success))
    write(out, eps, len(eps[0][1][0][0]), 4)
    return {"episodes": episodes, "steps": sum(len(e[1]) for e in eps), "successes": sum(bool(e[2]) for e in eps)}


def verify_py(model, trace, tol=TOL):
    t = read(trace)
    ag = GRUAgent.from_file(model)
    steps = match = 0
    maxe = 0.0
    for e in t["episodes"]:
        ag.reset(1)
        for x, lg, a in zip(e["obs"], e["logits"], e["act"]):
            b = int(ag.step(x)[0])
            match += b == int(a)
            maxe = max(maxe, float(np.abs(ag.logits[0].astype(np.float64) - lg.astype(np.float64)).max()))
            steps += 1
    return {"runtime": "python", "exec": "numpy-fp32", "steps": steps, "action_matches": match,
            "max_abs_logit_err": maxe, "tol": tol, "pass": match == steps and maxe < tol}


def verify_js(model, trace, tol=TOL):
    if shutil.which("node") is None:
        return {"runtime": "js", "skipped": "node not installed"}
    r = subprocess.run(["node", os.path.join(ROOT, "scripts", "ptrc_verify.js"), model, trace, str(tol)],
                       capture_output=True, text=True)
    if r.returncode not in (0, 1):
        return {"runtime": "js", "error": r.stderr.strip()[-400:]}
    d = json.loads(r.stdout)
    d["runtime"] = "js"
    return d


def verify_c(exe, model, trace, mode=None, lazy=False, packed=False, tol=TOL, borrow=False):
    cmd = [exe, "verify", model, trace, "--tol", repr(tol)]
    if mode:
        cmd += ["--mode", mode]
    if packed:
        cmd.append("--packed")
    if lazy:
        cmd.append("--lazy-bias")
    if borrow:
        cmd.append("--borrow")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode not in (0, 1):
        return {"runtime": "c99", "mode": mode, "error": (r.stderr or r.stdout).strip()[-400:], "returncode": r.returncode}
    d = json.loads(r.stdout)
    d.update({"runtime": "c99", "mode": mode or ("legacy --packed" if packed else "legacy")})
    return d


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


C_MODES = [("legacy", {}), ("legacy --packed", {"packed": True}), ("expanded", {"mode": "expanded"}),
           ("packed", {"mode": "packed"}), ("packed-stream", {"mode": "packed-stream"}),
           ("packed-stream lazy-bias", {"mode": "packed-stream", "lazy": True}),
           ("packed-stream lazy-bias borrow", {"mode": "packed-stream", "lazy": True, "borrow": True}),
           ("auto", {"mode": "auto"})]


def interop(out=None, episodes=50, exe=None):
    from . import build
    exe = exe or build.exe_name("c548")
    if not os.path.exists(exe):
        exe = build.build("c548")[0]
    os.makedirs(TRACES, exist_ok=True)
    fin = os.path.join(ROOT, "models", "finalists")
    stu = os.path.join(ROOT, "models", "students")
    cases = []
    # upstream fixtures, verified as shipped (traces made by upstream, not by us)
    cases.append(("upstream:gru_quant_bias", os.path.join(FIXTURES, "gru_quant_bias.pico"),
                  os.path.join(FIXTURES, "gru_quant_bias_trace.bin"), True))
    cases.append(("upstream:connectome_mixed", os.path.join(FIXTURES, "connectome_mixed.pico"),
                  os.path.join(FIXTURES, "connectome_ref_trace.bin"), False))  # connectome kind: C only
    models = [os.path.join(fin, f) for f in sorted(os.listdir(fin)) if f.endswith(".pico")]
    models += [os.path.join(stu, f) for f in ("core48_v2i2.pico", "nano12_v2i2.pico", "pico6_v2i2.pico",
                                              "core37_v2i3.pico", "micro21_v2i3.pico")]
    models.append(os.path.join(ROOT, "models", "baselines", "pico1_teacher.pico"))
    for m in models:
        tr = os.path.join(TRACES, os.path.basename(m).replace(".pico", f"_test0_{episodes}.ptrc"))
        g = gen(m, tr, episodes)
        cases.append((os.path.relpath(m, ROOT).replace("\\", "/"), m, tr, True, g))
    rows = []
    for c in cases:
        name, m, tr, gru = c[:4]
        g = c[4] if len(c) > 4 else None
        res = []
        if gru:
            res.append(verify_py(m, tr))
            res.append(verify_js(m, tr))
        for label, kw in C_MODES:
            d = verify_c(exe, m, tr, **kw)
            d["mode"] = label
            res.append(d)
        rows.append({"case": name, "model_sha256": sha(m), "model_bytes": os.path.getsize(m),
                     "format": open(m, "rb").read(4).decode("latin1"), "trace": os.path.relpath(tr, ROOT).replace("\\", "/"),
                     "trace_sha256": sha(tr), "generated_locally": g, "results": res})
    doc = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "tol": TOL, "episodes": episodes,
           "c_build": os.path.basename(exe),
           "seeds": f"TEST0..TEST0+{episodes - 1} ({TEST0}..{TEST0 + episodes - 1})", "exe": os.path.basename(exe),
           "all_pass": all(r.get("pass", False) for row in rows for r in row["results"] if "skipped" not in r),
           "rows": rows}
    out = out or os.path.join(ROOT, "evidence", "metrics", "runtime_interop.json")
    with open(out, "w") as f:
        json.dump(doc, f, indent=1)
    return doc


def main():
    ap = argparse.ArgumentParser(prog="python -m ascent.runtime.ptrc")
    sp = ap.add_subparsers(dest="cmd", required=True)
    g = sp.add_parser("gen"); g.add_argument("model"); g.add_argument("out")
    g.add_argument("--episodes", type=int, default=50); g.add_argument("--seed0", type=int, default=TEST0)
    v = sp.add_parser("verify"); v.add_argument("model"); v.add_argument("trace")
    v.add_argument("--runtime", default="py", choices=["py", "js", "c"]); v.add_argument("--mode")
    v.add_argument("--lazy-bias", action="store_true"); v.add_argument("--exe")
    i = sp.add_parser("interop"); i.add_argument("--episodes", type=int, default=50); i.add_argument("--out")
    i.add_argument("--profile", default="strict", help="C build profile to verify (strict | simd)")
    a = ap.parse_args()
    if a.cmd == "gen":
        print(json.dumps(gen(a.model, a.out, a.episodes, a.seed0)))
    elif a.cmd == "verify":
        if a.runtime == "py":
            d = verify_py(a.model, a.trace)
        elif a.runtime == "js":
            d = verify_js(a.model, a.trace)
        else:
            from . import build
            d = verify_c(a.exe or build.exe_name("c548"), a.model, a.trace, a.mode, a.lazy_bias)
        print(json.dumps(d))
        sys.exit(0 if d.get("pass") else 1)
    else:
        from . import build
        exe = build.exe_name("c548", profile=a.profile)
        if not os.path.exists(exe):
            exe = build.build("c548", profile=a.profile)[0]
        out = a.out or (None if a.profile == "strict" else os.path.join(ROOT, "evidence", "metrics", f"runtime_interop_{a.profile}.json"))
        d = interop(out, a.episodes, exe)
        d_profile = a.profile
        for row in d["rows"]:
            print(row["case"], " ".join(f"{r.get('runtime')}:{r.get('mode', '')}={'ok' if r.get('pass') else r.get('skipped', 'FAIL')}"
                                        for r in row["results"]))
        print("all_pass", d["all_pass"])


if __name__ == "__main__":
    main()
