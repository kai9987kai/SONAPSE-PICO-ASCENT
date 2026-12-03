"""Phase 1 - baseline reproduction.

    python -m ascent.reproduce --baseline all

1. fetch + SHA-256-verify the frozen teacher and student;
2. tensor manifests and exact parameter counts;
3. historical sets: TEST0 (200), TEST0+100000 (128), replay 2,100,000..199 @5%, fresh 2,473,000..255 clean/5%;
4. filter parity against the pinned original EgoConsensusWrapper source (if obtainable), vector-for-vector;
5. reference baselines (MapperExpert, privileged OracleBFS, random, heuristic) on the fresh set.
Writes evidence/metrics/reproduction.json and reports/BASELINE_REPRODUCTION data.
"""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
import os
import urllib.request

import numpy as np

from . import agents as A
from . import pico, rollout, splits, stats
from .env import ACTIONS, GridWorld
from .filters import FilteredAgent, OriginalGate

EGO_URL = ("https://gitlab.com/ai-village-agents/open-chat/village-world/-/raw/"
           "5ed84a2c97e2b8efc2546da8dc4266f084484a95/public/ego_consensus_eval.py")
EGO_SHA = "c7141d071f46b47b3a0e49c898f6406a4f073bfec8a474102cb26c0e63a23181"
# v0.3: the same script re-published by its author with an SPDX header (CC0-1.0 OR MIT, village-world 9975252) and
# vendored in third_party/argon/. Only comment lines differ; the EgoConsensusWrapper class AST is identical.
EGO_LICENSED_SHA = "e6957bdf2207870d8a38684cd9f83fcb2958feef0760ce809a38de400dd8c16b"
EGO_VENDORED = os.path.join(splits.ROOT, "third_party", "argon", "ego_consensus_eval.py")
CACHE = os.path.join(splits.ROOT, ".cache")

REPORTED = {
    "teacher": {"hist_test0_200": 166, "hist_fresh_256_clean": 201, "hist_fresh_256_noise05": 24,
                "hist_fresh_256_noise05_gated": 187, "hist_fresh_256_clean_gated": 201,
                "hist_replay_200_noise05": 17, "hist_replay_200_noise05_gated": 147},
    "student": {"hist_test0_200": 92, "hist_test0p100k_128": 77, "hist_fresh_256_clean": 141,
                "hist_fresh_256_noise05": 35, "hist_fresh_256_noise05_gated": 121, "hist_fresh_256_clean_gated": 141},
}


def load_reference_wrapper(offline=False, info=None):
    """Return the original EgoConsensusWrapper class (pinned, hash-checked), executing ONLY the class definition
    (never the module's top-level code). Sources, in order: the licensed vendored copy (third_party/argon), the
    cache, the pinned URL (skipped when offline). Returns None if none is available."""
    os.makedirs(CACHE, exist_ok=True)
    p = os.path.join(CACHE, "ego_consensus_eval.py")
    if os.path.exists(EGO_VENDORED):
        p, src_kind = EGO_VENDORED, "vendored (CC0-1.0 OR MIT)"
    else:
        src_kind = "cache"
        try:
            if not os.path.exists(p):
                if offline:
                    return None
                src_kind = "download"
                with urllib.request.urlopen(EGO_URL, timeout=60) as r:
                    open(p, "wb").write(r.read())
        except Exception:  # noqa: BLE001
            return None
    src = open(p, "rb").read()
    h = hashlib.sha256(src).hexdigest()
    if h not in (EGO_SHA, EGO_LICENSED_SHA):
        raise RuntimeError(f"reference filter checksum mismatch: {p} sha256 {h}")
    if info is not None:
        info.update({"source": src_kind, "path": os.path.relpath(p, splits.ROOT).replace("\\", "/"), "sha256": h})
    tree = ast.parse(src)
    cls = [n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "EgoConsensusWrapper"][0]
    ns = {"np": np, "ACTIONS": ACTIONS}
    exec(compile(ast.Module(body=[cls], type_ignores=[]), "ego_consensus_eval.py", "exec"), ns)
    return ns["EgoConsensusWrapper"]


class _Capture:
    """Fake agent capturing the vector the reference wrapper passes to its policy."""

    def __init__(self, inner):
        self.inner, self.seen = inner, None

    def reset(self, b):
        self.inner.reset(b)

    def step(self, x):
        self.seen = np.array(x, np.float32)
        return self.inner.step(x)


def filter_parity(Ref, seeds, noise):
    _, T = pico.load(A.TEACHER)
    from .policy import GRUAgent
    a1, a2 = GRUAgent(T), GRUAgent(T)
    cap = _Capture(a1)
    ref = Ref(cap)
    mine = OriginalGate()
    n_vec = n_eq = n_act = n_traces = trace_eq = 0
    for s in seeds:
        env = GridWorld(int(s), noise=noise)
        ref.reset(1)
        mine.reset(1)
        a2.reset(1)
        same = True
        while not env.done:
            x = env.obs()
            ar = int(ref.step(x[None])[0])
            y, g = mine.step(x[None])
            am = int(a2.step(y)[0])
            n_vec += 1
            n_eq += bool(np.array_equal(cap.seen[0], y[0]))
            n_act += ar == am
            same &= ar == am
            env.step(ar)
        n_traces += 1
        trace_eq += same
    return {"vectors": n_vec, "vectors_equal": n_eq, "actions_equal": n_act, "episodes": n_traces,
            "traces_equal": trace_eq, "noise": noise, "seeds": [seeds[0], seeds[-1]]}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.reproduce")
    ap.add_argument("--baseline", default="all")
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--offline", action="store_true", help="never use the network; local/vendored artifacts only")
    ap.add_argument("--out", default=None, help="results JSON (default evidence/metrics/reproduction.json)")
    ap.add_argument("--certificate", default=None, help="also write a reproducibility certificate JSON here")
    a = ap.parse_args(argv)
    out = {"artifacts": A.fetch_baselines(offline=a.offline)}
    for nm, path in (("teacher", A.TEACHER), ("student", A.STUDENT)):
        data = open(path, "rb").read()
        hdr, t = pico.parse(data)
        bd = pico.size_breakdown(data)
        out.setdefault("manifests", {})[nm] = {
            "model": hdr["model"], "params_exact": pico.param_count(t),
            "tensors": {k: {"shape": list(v.shape)} for k, v in t.items()}, "bytes": bd}
    H = 256
    out["param_count_note"] = {
        "reported": 219092, "exact_from_tensors": out["manifests"]["teacher"]["params_exact"],
        "dense_gru_formula": 3 * H * (55 + H) + 6 * H + 4 * H + 4,
        "explanation": "The released tensors are a standard dense GRU (w_ih 768x55, w_hh 768x256, b_ih, b_hh 768 each,"
                       " head 4x256 + 4) = 241,412 values. The figure 219,092 does not match any subset we could"
                       " identify (it is 22,320 lower); we report 241,412."}
    hist = {}
    for nm in ("teacher", "student"):
        r = {}
        ag = A.make(nm)
        gt = A.make(nm + "+asce_original")
        r["hist_test0_200"] = int(rollout.run(ag, splits.seeds("hist_test0_200"))["success"].sum())
        r["hist_test0p100k_128"] = int(rollout.run(ag, splits.seeds("hist_test0p100k_128"))["success"].sum())
        fs = splits.seeds("hist_fresh_256")
        r["hist_fresh_256_clean"] = int(rollout.run(ag, fs)["success"].sum())
        r["hist_fresh_256_noise05"] = int(rollout.run(ag, fs, noise=0.05)["success"].sum())
        g = rollout.run(gt, fs, noise=0.05)
        r["hist_fresh_256_noise05_gated"] = int(g["success"].sum())
        r["hist_fresh_256_noise05_gate_activations"] = int(g["gate"].sum())
        g = rollout.run(gt, fs)
        r["hist_fresh_256_clean_gated"] = int(g["success"].sum())
        r["hist_fresh_256_clean_gate_activations"] = int(g["gate"].sum())
        if nm == "teacher":
            rs = splits.seeds("hist_replay_200")
            r["hist_replay_200_noise05"] = int(rollout.run(ag, rs, noise=0.05)["success"].sum())
            r["hist_replay_200_noise05_gated"] = int(rollout.run(gt, rs, noise=0.05)["success"].sum())
        r["match"] = {k: (r.get(k) == v) for k, v in REPORTED[nm].items()}
        hist[nm] = r
        print(nm, json.dumps(r), flush=True)
    out["historical"] = hist
    base = {}
    fs = splits.seeds("hist_fresh_256")
    for spec in ("expert", "oracle", "random", "heuristic"):
        for nz in (0.0, 0.05):
            if spec == "oracle" and nz > 0:
                continue
            k = int(rollout.run(A.make(spec), fs, noise=nz)["success"].sum())
            base[f"{spec}_noise{nz}"] = {"wins": k, "n": 256, "rate": stats.fmt_rate(k, 256)}
    out["reference_baselines_fresh256"] = base
    print(json.dumps(base), flush=True)
    ref_info = {}
    Ref = load_reference_wrapper(a.offline, ref_info)
    out["filter_reference"] = ref_info or "unavailable"
    if Ref is None:
        out["filter_parity"] = "reference unavailable (offline)"
    else:
        n = 16 if a.quick else 128
        out["filter_parity"] = [filter_parity(Ref, list(splits.seeds("hist_fresh_256", n)), nz) for nz in (0.0, 0.05, 0.10)]
        print(json.dumps(out["filter_parity"]), flush=True)
    d = os.path.join(splits.ROOT, "evidence", "metrics")
    os.makedirs(d, exist_ok=True)
    json.dump(out, open(a.out or os.path.join(d, "reproduction.json"), "w"), indent=1)
    allm = all(all(v["match"].values()) for v in hist.values())
    if a.certificate:
        from .certificate import write_certificate
        write_certificate(a.certificate, out, allm)
    print("ALL HISTORICAL COUNTS REPRODUCED" if allm else "MISMATCH - see reproduction.json")
    return 0 if allm else 1


if __name__ == "__main__":
    raise SystemExit(main())
