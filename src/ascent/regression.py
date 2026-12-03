"""Baseline-vs-candidate regression tooling (v0.3).

    python -m ascent.regression snapshot --root <checkout> --out evidence/manifests/V03_CANDIDATE.json [--pytest "117 passed, 1 skipped"]
    python -m ascent.regression compare  --baseline evidence/manifests/V03_BASELINE.json \\
                                         --candidate evidence/manifests/V03_CANDIDATE.json [--report reports/generated/REGRESSION.md]

`snapshot` runs the checkout's OWN code (PYTHONPATH=<root>/src, its own C sources) so the same rules describe the
baseline commit and the candidate. `compare` exits 1 on any unexplained regression:
  * a model file, CLI command, CLI option, build tag, filter preset, agent-spec token, environment family/variant,
    split, web-lab element or evidence file present in the baseline but missing in the candidate;
  * a model or historical-evidence file whose SHA-256 changed;
  * a split definition that changed;
  * C runtime: a model that loads in the baseline but not the candidate, or that gets more weight RAM / agent bytes
    in the same mode, or whose action/logit parity on a fixed probe differs between baseline and candidate builds;
  * a test summary with fewer passes or any failure.
Additions are listed but are never regressions. Tolerances are not configurable here on purpose.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import re
import subprocess
import sys
import time

CLI_MODULES = ["ascent.reproduce", "ascent.train", "ascent.campaign", "ascent.evaluate", "ascent.ablate",
               "ascent.benchmark", "ascent.audit_memory", "ascent.report", "ascent.publish", "ascent.runtime.build",
               "ascent.runtime.verify", "ascent.runtime.ptrc", "ascent.runtime.memaudit", "ascent.regression"]
WEB_IDS = re.compile(r'id="([A-Za-z][\w-]*)"')


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def sha_text(p):
    """SHA-256 of a text file with CRLF normalised to LF, so a git checkout with core.autocrlf (Windows) and one
    without hash the same committed content. Used for evidence JSON only; binary models are hashed byte-exact."""
    return hashlib.sha256(open(p, "rb").read().replace(b"\r\n", b"\n")).hexdigest()


def _py(root, code, timeout=600):
    env = dict(os.environ, PYTHONPATH=os.path.join(root, "src"), PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-c", code], cwd=root, env=env, capture_output=True, text=True, timeout=timeout)
    if r.returncode:
        raise RuntimeError(r.stderr[-2000:])
    return json.loads(r.stdout.strip().splitlines()[-1])


def _help(root, mod):
    env = dict(os.environ, PYTHONPATH=os.path.join(root, "src"), PYTHONIOENCODING="utf-8")
    r = subprocess.run([sys.executable, "-m", mod, "--help"], cwd=root, env=env, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        return None
    return sorted(set(re.findall(r"(--[a-z][\w-]*)", r.stdout)))


def _c_probe(root):
    """Build the checkout's own CLI (c548) into a temp dir and record info + a fixed 300-step probe per model."""
    import tempfile
    c = os.path.join(root, "runtimes", "c99")
    srcs = [os.path.join(c, f) for f in ("ascent_cli.c", "ascent_v2.c", "ascent_stream.c", "asce_filter.c")
            if os.path.exists(os.path.join(c, f))] + [os.path.join(c, "vendor", "pico_runtime.c")]
    out = os.path.join(tempfile.mkdtemp(), "probe_cli" + (".exe" if os.name == "nt" else ""))
    cmd = [sys.executable, "-m", "ziglang", "cc", "-std=c99", "-O2", "-DASCE_T=16", "-DASCE_WB=4", "-DASCE_RB=4",
           "-o", out] + srcs + (["-lpsapi"] if os.name == "nt" else ["-lm"])
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        return {"build_error": r.stderr[-1000:]}
    import numpy as np
    rng = np.random.default_rng(1234)
    probe = []
    for t in range(300):
        x = (rng.random(55) < 0.25).astype(int)
        x[50:55] = 0
        x[50 + t % 4] = 1
        probe.append("O " + " ".join(map(str, x)))
    lines = []
    for i in range(0, 300, 60):
        lines += ["R"] + probe[i:i + 60]
    stdin = "\n".join(lines + ["Q"]) + "\n"
    res = {}
    models = sorted(glob.glob(os.path.join(root, "models", "finalists", "*.pico"))) + \
        [os.path.join(root, "models", "baselines", "pico1_teacher.pico")]
    for m in models:
        key = os.path.relpath(m, root).replace("\\", "/")
        res[key] = {}
        for label, flags in (("fp32", []), ("packed", ["--packed"])):
            i = subprocess.run([out, "info", m] + flags, capture_output=True, text=True)
            if i.returncode:
                res[key][label] = {"load_error": i.stderr.strip()}
                continue
            info = json.loads(i.stdout)
            for filt in ("none", "orig", "compact"):
                p = subprocess.run([out, "run", m, "--filter", filt] + flags, input=stdin, capture_output=True, text=True)
                rows = [l.split() for l in p.stdout.splitlines()]
                res[key][f"{label}/{filt}"] = {"actions": "".join(r[0] for r in rows), "gates": "".join(r[1] for r in rows),
                                               "logits": [[float(v) for v in r[2:6]] for r in rows]}
            res[key][label] = {k: info[k] for k in ("weight_ram_bytes", "agent_state_scratch_bytes", "file_bytes")}
    return res


def snapshot(root, pytest_summary=None, c_probe=True):
    root = os.path.abspath(root)
    git = lambda *a: subprocess.run(["git", "-C", root, *a], capture_output=True, text=True).stdout.strip()
    snap = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "root_commit": git("rev-parse", "HEAD"),
            "dirty_files": git("status", "--porcelain").splitlines()}
    snap["models"] = {os.path.relpath(p, root).replace("\\", "/"): sha(p)
                      for p in sorted(glob.glob(os.path.join(root, "models", "**", "*.pico"), recursive=True))}
    snap["historical_evidence"] = {os.path.relpath(p, root).replace("\\", "/"): sha_text(p)
                                   for pat in ("evidence/metrics/*.json", "evidence/manifests/FREEZE.json",
                                               "evidence/ablations/*.json")
                                   for p in sorted(glob.glob(os.path.join(root, pat)))}
    snap["cli"] = {m: _help(root, m) for m in CLI_MODULES}
    snap["registry"] = _py(root, """
import json, inspect
from ascent import filters, env, splits, families
from ascent.runtime import build
tags = list(getattr(build, 'TAGS', list(build.COMPACT)))
print(json.dumps({'build_tags': tags, 'filter_presets': sorted(filters.COMPACT_PRESETS) + ['asce_original'],
  'env_variants': sorted(env.VARIANTS), 'families': sorted(families.FAMILIES),
  'splits': {k: list(v) for k, v in splits.SPLITS.items()}}))
""")
    w = os.path.join(root, "web", "index.html")
    snap["web"] = {"exists": os.path.exists(w), "ids": sorted(set(WEB_IDS.findall(open(w, encoding="utf-8").read()))) if os.path.exists(w) else []}
    snap["tests"] = pytest_summary
    snap["c_runtime"] = _c_probe(root) if c_probe else None
    try:
        snap["deps"] = _py(root, "import json,numpy,torch,sys;print(json.dumps({'python':sys.version.split()[0],'numpy':numpy.__version__,'torch':torch.__version__}))")
    except Exception as e:  # noqa: BLE001
        snap["deps"] = {"error": str(e)[-200:]}
    return snap


def _parse_tests(s):
    if not s:
        return None
    g = lambda k: int(m.group(1)) if (m := re.search(rf"(\d+) {k}", s)) else 0
    return {"passed": g("passed"), "failed": g("failed"), "skipped": g("skipped"), "errors": g("error")}


def compare(base, cand):
    reg, add, info = [], [], []

    def missing(kind, b, c):
        for k in sorted(set(b) - set(c)):
            reg.append(f"{kind} missing: {k}")
        for k in sorted(set(c) - set(b)):
            add.append(f"{kind} added: {k}")

    missing("model", base["models"], cand["models"])
    for k in set(base["models"]) & set(cand["models"]):
        if base["models"][k] != cand["models"][k]:
            reg.append(f"model hash changed: {k}")
    missing("evidence", base["historical_evidence"], cand["historical_evidence"])
    for k in set(base["historical_evidence"]) & set(cand["historical_evidence"]):
        if base["historical_evidence"][k] != cand["historical_evidence"][k]:
            reg.append(f"historical evidence changed: {k}")
    for mod, opts in base["cli"].items():
        c = cand["cli"].get(mod)
        if opts is None:
            info.append(f"baseline CLI {mod} had no working --help")
            continue
        if c is None:
            reg.append(f"CLI command missing or broken: python -m {mod}")
            continue
        for o in sorted(set(opts) - set(c)):
            reg.append(f"CLI option missing: {mod} {o}")
        for o in sorted(set(c) - set(opts)):
            add.append(f"CLI option added: {mod} {o}")
    for mod in set(cand["cli"]) - set(base["cli"]):
        add.append(f"CLI command added: {mod}")
    for k in ("build_tags", "filter_presets", "env_variants", "families"):
        missing(k, base["registry"][k], cand["registry"][k])
    for k, v in base["registry"]["splits"].items():
        if cand["registry"]["splits"].get(k) != v:
            reg.append(f"split changed or missing: {k} {v} -> {cand['registry']['splits'].get(k)}")
    missing("web element", base["web"]["ids"], cand["web"]["ids"])
    bt, ct = _parse_tests(base.get("tests")), _parse_tests(cand.get("tests"))
    if bt and ct:
        if ct["failed"] or ct["errors"]:
            reg.append(f"test failures in candidate: {cand['tests']}")
        if ct["passed"] < bt["passed"]:
            reg.append(f"fewer tests pass: {bt['passed']} -> {ct['passed']}")
        info.append(f"tests baseline [{base['tests']}] candidate [{cand['tests']}]")
    bc, cc = base.get("c_runtime") or {}, cand.get("c_runtime") or {}
    if "build_error" in cc:
        reg.append("candidate C runtime failed to build: " + cc["build_error"][-300:])
    for m, modes in bc.items():
        if m == "build_error":
            continue
        cm = cc.get(m, {})
        for mode, b in modes.items():
            c = cm.get(mode)
            if c is None:
                reg.append(f"C {m} {mode}: missing in candidate")
            elif "load_error" in c and "load_error" not in b:
                reg.append(f"C {m} {mode}: no longer loads ({c['load_error']})")
            elif "weight_ram_bytes" in b:
                for k in ("weight_ram_bytes", "agent_state_scratch_bytes"):
                    if c.get(k, 1 << 60) > b[k]:
                        reg.append(f"C {m} {mode}: {k} {b[k]} -> {c.get(k)}")
            elif "actions" in b:
                if c["actions"] != b["actions"] or c["gates"] != b["gates"]:
                    reg.append(f"C {m} {mode}: actions/gates differ from baseline build")
                else:
                    d = max((abs(x - y) for rb, rc in zip(b["logits"], c["logits"]) for x, y in zip(rb, rc)), default=0.0)
                    info.append(f"C {m} {mode}: actions+gates identical, max |dlogit| vs baseline build {d:.3g}")
                    if d > 1e-5:
                        reg.append(f"C {m} {mode}: logits differ from baseline build by {d:.3g} (> 1e-5)")
    return {"regressions": reg, "additions": add, "info": info, "pass": not reg}


def report_md(res, base, cand):
    L = ["# Regression comparison (generated by `python -m ascent.regression compare`)", "",
         f"* baseline: `{base['root_commit']}` ({len(base['dirty_files'])} uncommitted files), snapshot {base['generated']}",
         f"* candidate: `{cand['root_commit']}` ({len(cand['dirty_files'])} uncommitted files), snapshot {cand['generated']}",
         f"* verdict: **{'PASS: no regressions' if res['pass'] else 'FAIL'}**", "", f"## Regressions ({len(res['regressions'])})", ""]
    L += [f"* {r}" for r in res["regressions"]] or ["None."]
    L += ["", f"## Additions ({len(res['additions'])})", ""] + [f"* {a}" for a in res["additions"]]
    L += ["", "## Checks that passed with detail", ""] + [f"* {i}" for i in res["info"]]
    return "\n".join(L) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.regression")
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("snapshot")
    s.add_argument("--root", default=".")
    s.add_argument("--out", required=True)
    s.add_argument("--pytest", default=None, help='pytest summary line, e.g. "117 passed, 1 skipped"')
    s.add_argument("--no-c", action="store_true")
    c = sp.add_parser("compare")
    c.add_argument("--baseline", required=True)
    c.add_argument("--candidate", required=True)
    c.add_argument("--report", default=None)
    c.add_argument("--json", default=None)
    a = ap.parse_args(argv)
    if a.cmd == "snapshot":
        snap = snapshot(a.root, a.pytest, not a.no_c)
        with open(a.out, "w") as f:
            json.dump(snap, f, indent=1)
        print(a.out)
        return 0
    base, cand = json.load(open(a.baseline)), json.load(open(a.candidate))
    res = compare(base, cand)
    if a.json:
        json.dump(res, open(a.json, "w"), indent=1)
    if a.report:
        open(a.report, "w", encoding="utf-8").write(report_md(res, base, cand))
    print(json.dumps({"pass": res["pass"], "regressions": res["regressions"][:50], "n_additions": len(res["additions"])}, indent=1))
    return 0 if res["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
