"""Reproducibility certificate (v0.3): what was reproduced, from which bytes, on which machine.

Written by `python -m ascent.reproduce --baseline all --certificate <path>`. It restates evidence produced in the same
run; it adds nothing that was not measured. Cross-runtime fields are copied from evidence/metrics/runtime_interop.json
and runtime_parity_v03.json when present, with their own generation times, so their age is visible.
"""
from __future__ import annotations

import hashlib
import json
import os
import platform
import subprocess
import sys
import time

from . import splits

ROOT = splits.ROOT


def _git(*a):
    try:
        return subprocess.run(["git", "-C", ROOT, *a], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:  # noqa: BLE001
        return None


def _versions():
    v = {"python": sys.version.split()[0], "platform": platform.platform(), "machine": platform.machine()}
    for mod in ("numpy", "torch", "scipy", "pandas"):
        try:
            v[mod] = __import__(mod).__version__
        except Exception:  # noqa: BLE001
            v[mod] = None
    try:
        v["zig_cc"] = subprocess.run([sys.executable, "-m", "ziglang", "version"], capture_output=True, text=True,
                                     timeout=60).stdout.strip()
    except Exception:  # noqa: BLE001
        v["zig_cc"] = None
    try:
        v["node"] = subprocess.run(["node", "--version"], capture_output=True, text=True, timeout=20).stdout.strip()
    except Exception:  # noqa: BLE001
        v["node"] = None
    return v


def _load(name):
    p = os.path.join(ROOT, "evidence", "metrics", name)
    return json.load(open(p)) if os.path.exists(p) else None


def write_certificate(path, repro, all_match):
    hist = repro.get("historical", {})
    fp = repro.get("filter_parity")
    interop = _load("runtime_interop.json")
    parity = _load("runtime_parity_v03.json")
    cert = {
        "certificate": "SONAPSE-PICO-ASCENT reproducibility certificate",
        "generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "repository": {"commit": _git("rev-parse", "HEAD"), "dirty": bool(_git("status", "--porcelain"))},
        "environment": _versions(),
        "artifacts": repro.get("artifacts"),
        "filter_reference": repro.get("filter_reference"),
        "splits": {k: {"start": v[0], "stop": v[1]} for k, v in splits.SPLITS.items()} if hasattr(splits, "SPLITS") else None,
        "historical_counts": {
            "matched": sum(sum(v["match"].values()) for v in hist.values()),
            "total": sum(len(v["match"]) for v in hist.values()),
            "detail": {k: {m: {"observed": v.get(m), "reported": ok} for m, ok in v["match"].items()} for k, v in hist.items()},
        },
        "filtered_steps": None if not isinstance(fp, list) else {
            "vectors": sum(x["vectors"] for x in fp), "vectors_equal": sum(x["vectors_equal"] for x in fp),
            "actions_equal": sum(x["actions_equal"] for x in fp), "episodes": sum(x["episodes"] for x in fp),
            "traces_equal": sum(x["traces_equal"] for x in fp)},
        "c99_python_parity": None if not parity else {
            "rows": len(parity), "steps": sum(r["steps"] for r in parity),
            "action_eq": sum(r["action_eq"] for r in parity), "gate_eq": sum(r["gate_eq"] for r in parity),
            "obs_eq": sum(r["obs_eq"] for r in parity), "trace_eq": sum(r["trace_eq"] for r in parity),
            "episodes": sum(r["episodes"] for r in parity),
            "max_logit_diff": max(r["max_logit_diff"] for r in parity)},
        "cross_runtime_ptrc": None if not interop else {
            "generated": interop["generated"], "c_build": interop.get("c_build"), "tol": interop["tol"],
            "all_pass": interop["all_pass"],
            "failures": [{"case": row["case"], "runtime": r.get("runtime"), "mode": r.get("mode"),
                          "action_matches": r.get("action_matches"), "steps": r.get("steps"),
                          "max_abs_logit_err": r.get("max_abs_logit_err")}
                         for row in interop["rows"] for r in row["results"] if not r.get("pass") and "skipped" not in r]},
        "verdict": "ALL HISTORICAL COUNTS REPRODUCED" if all_match else "MISMATCH",
    }
    blob = json.dumps(cert, indent=1, sort_keys=True)
    cert["sha256_of_body"] = hashlib.sha256(blob.encode()).hexdigest()
    with open(path, "w") as f:
        json.dump(cert, f, indent=1, sort_keys=True)
    return cert
