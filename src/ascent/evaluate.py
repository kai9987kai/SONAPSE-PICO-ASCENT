"""Paired evaluation over a versioned split.

    python -m ascent.evaluate --suite validation --agents teacher student models/finalists/core.pico+asce_c548
           [--n 512] [--noise 0 0.05] [--variant default] [--tag name]

Writes evidence/metrics/eval_<tag>.parquet (one row per agent x condition x layout) and a JSON summary with
Wilson intervals and exact McNemar tests (Holm-adjusted) of every agent against the reference agent (first).
`locked_final` requires the FREEZE manifest (see splits.py).
"""
from __future__ import annotations

import argparse
import json
import os
import time

import numpy as np
import pandas as pd

from . import agents as A
from . import rollout, splits, stats


def evaluate(specs, suite, n=None, noises=(0.0,), variant="default", corr=None, levels=None, tag=None, verbose=True):
    seeds = list(splits.seeds(suite, n))
    if suite == "locked_final":
        shas = [A.describe(s).get("sha256") for s in specs]
        # pinned historical baselines are fixed by hash, not selected; every other model must be frozen
        splits.assert_unlocked([s for s in shas if s and s not in (A.TEACHER_SHA, A.STUDENT_SHA)])
    rows = []
    conds = [("noise", p) for p in noises] if corr is None else [(corr, p) for p in levels]
    for spec in specs:
        for kind, p in conds:
            ag = A.make(spec)
            t0 = time.time()
            if kind == "noise":
                r = rollout.run(ag, seeds, variant=variant, noise=p)
            else:
                r = rollout.run(ag, seeds, variant=variant, corr=kind, p=p)
            for i in range(len(seeds)):
                rows.append({"suite": suite, "variant": variant, "agent": spec, "corruption": kind, "level": p,
                             "seed": int(r["seed"][i]), "fingerprint": r["fingerprint"][i],
                             "success": bool(r["success"][i]), "collected": int(r["collected"][i]),
                             "n_res": int(r["n_res"][i]), "steps": int(r["steps"][i]),
                             "gate": bool(r["gate"][i]) if "gate" in r else None,
                             "coverage": float(r["coverage"][i]), "died": bool(r["died"][i])})
            if verbose:
                print(f"  {spec:55s} {kind}:{p:<5} {stats.fmt_rate(int(r['success'].sum()), len(seeds))}  "
                      f"({time.time() - t0:.1f}s)", flush=True)
    df = pd.DataFrame(rows)
    summ = summarize(df, specs[0])
    if tag:
        d = os.path.join(splits.ROOT, "evidence", "metrics")
        os.makedirs(d, exist_ok=True)
        df.to_parquet(os.path.join(d, f"eval_{tag}.parquet"), index=False)
        json.dump({"suite": suite, "split_version": splits.VERSION, "seeds": [seeds[0], seeds[-1]],
                   "agents": [A.describe(s) for s in specs], "summary": summ},
                  open(os.path.join(d, f"eval_{tag}.json"), "w"), indent=1)
    return df, summ


def summarize(df, ref):
    out = []
    pvals = []
    for (kind, p, var), g in df.groupby(["corruption", "level", "variant"], sort=False):
        base = g[g.agent == ref].sort_values("seed")
        for spec, h in g.groupby("agent", sort=False):
            h = h.sort_values("seed")
            k, n = int(h.success.sum()), len(h)
            lo, hi = stats.wilson(k, n)
            row = {"agent": spec, "corruption": kind, "level": p, "variant": var, "wins": k, "n": n,
                   "success": k / n, "ci95": [lo, hi], "collected_frac": float((h.collected / h.n_res).mean()),
                   "gate_rate": float(h.gate.mean()) if h.gate.notna().all() else None}
            if spec != ref and len(base) == n:
                b01, b10, pv = stats.mcnemar_exact(base.success.values, h.success.values)
                d, dlo, dhi = stats.paired_diff_ci(base.success.values, h.success.values)
                row.update({"vs_ref": ref, "gains": b01, "losses": b10, "mcnemar_p": pv, "diff": d,
                            "diff_ci95": [dlo, dhi]})
                pvals.append((len(out), pv))
            out.append(row)
    if pvals:
        adj = stats.holm([p for _, p in pvals])
        for (i, _), a in zip(pvals, adj):
            out[i]["mcnemar_p_holm"] = a
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.evaluate")
    ap.add_argument("--suite", default="validation", choices=[k for k in splits.SPLITS if k != "train"])
    ap.add_argument("--agents", nargs="+", default=["teacher", "student", "teacher+asce_original",
                                                    "student+asce_original"])
    ap.add_argument("--n", type=int, default=None)
    ap.add_argument("--noise", type=float, nargs="*", default=[0.0, 0.05])
    ap.add_argument("--variant", default="default")
    ap.add_argument("--tag", default=None)
    a = ap.parse_args(argv)
    A.fetch_baselines()
    tag = a.tag or f"{a.suite}_{a.variant}"
    _, summ = evaluate(a.agents, a.suite, a.n, a.noise, a.variant, tag=tag)
    for r in summ:
        extra = f"  vs ref: +{r['gains']}/-{r['losses']} p={r['mcnemar_p']:.3g}" if "gains" in r else ""
        print(f"{r['agent']:55s} {r['corruption']}:{r['level']:<5} {r['wins']}/{r['n']} {100 * r['success']:.1f}%{extra}")


if __name__ == "__main__":
    main()
