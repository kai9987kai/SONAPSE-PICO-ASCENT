"""Robustness benchmark: every corruption mechanism x level, reported separately (no aggregate across mechanisms).

    python -m ascent.benchmark --suite robustness [--split validation] [--n 256] [--agents ...] [--kinds flip ...]

Per (agent, mechanism): success at each level, area under the robustness curve (trapezoid over level in [0, 0.30],
normalised by 0.30), relative degradation vs clean, worst tested level.
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np
import pandas as pd

from . import agents as A
from . import corruption as C
from . import splits
from .evaluate import evaluate


def aurc(levels, succ):
    lv, sc = np.asarray(levels), np.asarray(succ)
    o = np.argsort(lv)
    return float(np.trapezoid(sc[o], lv[o]) / (lv.max() - lv.min()))


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.benchmark")
    ap.add_argument("--suite", default="robustness")
    ap.add_argument("--split", default="validation")
    ap.add_argument("--n", type=int, default=256)
    ap.add_argument("--agents", nargs="+", default=["teacher", "student", "teacher+asce_original", "student+asce_original"])
    ap.add_argument("--kinds", nargs="+", default=list(C.KINDS))
    ap.add_argument("--levels", type=float, nargs="+", default=list(C.LEVELS))
    ap.add_argument("--tag", default=None)
    a = ap.parse_args(argv)
    A.fetch_baselines()
    tag = a.tag or f"robustness_{a.split}"
    frames = []
    for kind in a.kinds:
        print(f"== {kind}", flush=True)
        df, _ = evaluate(a.agents, a.split, a.n, corr=kind, levels=a.levels)
        frames.append(df)
    df = pd.concat(frames)
    # level 0 rows are clean runs (corruption None) - identical across kinds; keep for curves
    d = os.path.join(splits.ROOT, "evidence", "metrics")
    os.makedirs(d, exist_ok=True)
    df.to_parquet(os.path.join(d, f"{tag}.parquet"), index=False)
    summ = []
    for (agent, kind), g in df.groupby(["agent", "corruption"], sort=False):
        curve = g.groupby("level").success.mean()
        clean = float(curve.get(0.0, np.nan))
        summ.append({"agent": agent, "mechanism": kind, "curve": {str(k): float(v) for k, v in curve.items()},
                     "aurc": aurc(curve.index, curve.values), "clean": clean,
                     "worst": float(curve.min()), "rel_degradation_at_5pct":
                         float(1 - curve.get(0.05, np.nan) / clean) if clean > 0 else None})
    json.dump({"split": a.split, "n": a.n, "levels": a.levels, "definitions": C.__doc__, "summary": summ},
              open(os.path.join(d, f"{tag}.json"), "w"), indent=1)
    for s in summ:
        print(f"{s['agent']:45s} {s['mechanism']:9s} AURC {s['aurc']:.3f} clean {s['clean']:.3f} "
              + " ".join(f"{float(k):.3f}:{v:.2f}" for k, v in s["curve"].items()))


if __name__ == "__main__":
    main()
