"""Evaluate the caveat-closing experiments: training-seed replicates, MPMC, continual learning.

    python experiments/extensions_eval.py freeze      # add replicate SHAs to FREEZE.json (before any test eval)
    python experiments/extensions_eval.py replicates  # public_test + locked_final for every replicate
    python experiments/extensions_eval.py mpmc        # dev: choose confidence threshold; public_test: compare
    python experiments/extensions_eval.py continual   # public_test on default + dense
    python experiments/extensions_eval.py summary     # evidence/metrics/extensions_summary.json + generated tables
"""
from __future__ import annotations

import datetime
import hashlib
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from ascent import evaluate, splits, stats  # noqa: E402

R = splits.ROOT
M = os.path.join(R, "evidence", "metrics")
FIN = {  # recipe -> (seed-0 finalist file, replicate student id prefix)
    "ascent_plus52_10k": ("models/finalists/ascent_plus52_10k.pico", "plus52_v2i4"),
    "ascent_core28_5k": ("models/finalists/ascent_core28_5k.pico", "core28_v1"),
    "ascent_core28n_5k": ("models/finalists/ascent_core28n_5k.pico", "core28_v1_noise"),
    "ascent_micro14_2k5": ("models/finalists/ascent_micro14_2k5.pico", "micro14_v1"),
    "ascent_nano9_1k": ("models/finalists/ascent_nano9_1k.pico", "nano9_v2i3"),
    "ascent_pico4_512": ("models/finalists/ascent_pico4_512.pico", "pico4_v2i3"),
}
SEEDS = (0, 1, 2)


def model_for(recipe, s):
    f, pre = FIN[recipe]
    return f if s == 0 else f"models/students/{pre}_s{s}.pico"


def sha(p):
    return hashlib.sha256(open(os.path.join(R, p), "rb").read()).hexdigest()


def freeze():
    fz = json.load(open(splits.FREEZE))
    if "replicates_frozen_at" in fz:
        print("replicates already frozen")
        return
    for rec in FIN:
        for s in SEEDS[1:]:
            p = model_for(rec, s)
            fz["models"][f"{rec}__seed{s}"] = {"source": p, "sha256": sha(p), "bytes": os.path.getsize(os.path.join(R, p)),
                                               "replicate_of": rec, "train_seed": s}
    fz["replicates_frozen_at"] = datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")
    fz["replicates_note"] = ("Training-seed replicates (seeds 1, 2) of every finalist recipe. All are reported; none was "
                             "selected. Frozen by SHA-256 before any public_test or locked_final evaluation.")
    json.dump(fz, open(splits.FREEZE, "w"), indent=1)
    print("frozen", sum(1 for k in fz["models"] if "__seed" in k), "replicates")


def replicates():
    specs = []
    for rec in FIN:
        for s in SEEDS[1:]:
            p = model_for(rec, s)
            specs += [p, p + "+asce_c548"]
    evaluate.evaluate(specs, "public_test", noises=(0.0, 0.05), tag="replicates_public_test")
    evaluate.evaluate(specs, "locked_final", noises=(0.0, 0.05), tag="replicates_locked_final")


def core_models():
    return {s: model_for("ascent_core28_5k", s) for s in SEEDS}


KINDS = ("mpmc", "mpmcw", "asce_c548,mpmc", "asce_c548,mpmcw")
CONFS = (0.7, 0.8, 0.9, 0.95, 0.99)


def tok(kind, c):
    return f"{kind}{int(round(c * 100))}"


def mpmc():
    dev = []
    for s in SEEDS:
        p = f"models/students/mpmc28_s{s}.pico"
        dev += [p, p + "+asce_c548"] + [f"{p}+{tok(k, c)}" for k in KINDS for c in CONFS]
    df, _ = evaluate.evaluate(dev, "dev", n=256, noises=(0.05,), tag="mpmc_dev_conf")
    best, table = {}, {}
    for kind in KINDS:
        sc = {c: float(np.mean([df[df.agent == f"models/students/mpmc28_s{s}.pico+{tok(kind, c)}"].success.mean()
                                for s in SEEDS])) for c in CONFS}
        table[kind] = sc
        best[kind] = max(sc, key=sc.get)
    json.dump({"dev_split": "dev[0:256] at 5% flip, mean over 3 training seeds", "scores": table, "chosen": best},
              open(os.path.join(M, "mpmc_conf.json"), "w"), indent=1)
    specs = []
    for s in SEEDS:
        c = core_models()[s]
        p = f"models/students/mpmc28_s{s}.pico"
        specs += [c, c + "+asce_c548", p, p + "+asce_c548"] + [f"{p}+{tok(k, best[k])}" for k in KINDS]
    evaluate.evaluate(specs, "public_test", noises=(0.0, 0.05), tag="mpmc_public_test")


def continual():
    specs = ["models/finalists/ascent_core28_5k.pico"]
    for s in SEEDS:
        for arm in ("naive", "ewc", "replay"):
            specs.append(f"models/students/cl_dense_{arm}_s{s}.pico")
    for v in ("default", "dense"):
        evaluate.evaluate(specs, "public_test", noises=(0.0,), variant=v, tag=f"continual_public_test_{v}")


def _succ(df, agent, level=0.0):
    g = df[(df.agent == agent) & (df.level == level)].sort_values("seed")
    return g.success.values.astype(bool)


def _cmp(name, y, x):
    gains, losses, p = stats.mcnemar_exact(y, x)
    d, lo, hi = stats.paired_diff_ci(y, x)
    return {"comparison": name, "n": len(x), "ref": float(y.mean()), "arm": float(x.mean()), "diff": d,
            "diff_ci95": [lo, hi], "gains": gains, "losses": losses, "p": p}


def msd(v):
    v = np.asarray(v, float)
    return {"per_seed": [float(x) for x in v], "mean": float(v.mean()), "sd": float(v.std(ddof=1)) if len(v) > 1 else 0.0,
            "min": float(v.min()), "max": float(v.max())}


def summary():
    out = {}
    L = []
    # ---- replicates
    rep = {}
    for split, base_tag, rep_tag in (("public_test", "public_test_final", "replicates_public_test"),
                                     ("locked_final", "locked_final", "replicates_locked_final")):
        b = pd.read_parquet(os.path.join(M, f"eval_{base_tag}.parquet"))
        r = pd.read_parquet(os.path.join(M, f"eval_{rep_tag}.parquet"))
        df = pd.concat([b, r])
        for rec in FIN:
            clean = [_succ(df, model_for(rec, s)).mean() for s in SEEDS]
            filt = [_succ(df, model_for(rec, s) + "+asce_c548", 0.05).mean() for s in SEEDS]
            raw5 = [_succ(df, model_for(rec, s), 0.05).mean() for s in SEEDS]
            rep.setdefault(rec, {})[split] = {"clean": msd(clean), "noise5_c548": msd(filt), "noise5_raw": msd(raw5)}
        st = _succ(df, "student").mean() if "student" in set(df.agent) else None
        rep.setdefault("_baselines", {})[split] = {"argon_student_clean": None if st is None else float(st)}
    out["replicates"] = rep
    L += ["## Training-seed replicates (3 seeds per recipe; seed 0 = frozen finalist)", "",
          "| Recipe | Split | Clean mean ± sd [min, max] | 5% + c548 mean ± sd | 5% raw mean ± sd |", "|---|---|---|---|---|"]
    for rec in FIN:
        for split in ("public_test", "locked_final"):
            e = rep[rec][split]
            f = lambda d: f"{100 * d['mean']:.1f} ± {100 * d['sd']:.1f} [{100 * d['min']:.1f}, {100 * d['max']:.1f}]"  # noqa: E731
            L.append(f"| {rec} | {split} | {f(e['clean'])} | {f(e['noise5_c548'])} | {f(e['noise5_raw'])} |")
    # ---- MPMC
    if os.path.exists(os.path.join(M, "eval_mpmc_public_test.parquet")):
        df = pd.read_parquet(os.path.join(M, "eval_mpmc_public_test.parquet"))
        ch = json.load(open(os.path.join(M, "mpmc_conf.json")))["chosen"]
        g = {k: "+" + tok(k, ch[k]) for k in KINDS}
        rows, agg = [], {}
        for s in SEEDS:
            c, p = core_models()[s], f"models/students/mpmc28_s{s}.pico"
            cmp = [
                (f"seed {s}: MPMC-trained vs core28, clean", _succ(df, c), _succ(df, p)),
                (f"seed {s}: MPMC-trained vs core28, 5% raw", _succ(df, c, .05), _succ(df, p, .05)),
                (f"seed {s}: MPMC-trained+c548 vs core28+c548, 5%", _succ(df, c + "+asce_c548", .05), _succ(df, p + "+asce_c548", .05)),
                (f"seed {s}: MPMC gate (all bits) vs no filter, 5%", _succ(df, p, .05), _succ(df, p + g["mpmc"], .05)),
                (f"seed {s}: MPMC gate (walls only) vs no filter, 5%", _succ(df, p, .05), _succ(df, p + g["mpmcw"], .05)),
                (f"seed {s}: c548+MPMC(walls) vs c548, 5%", _succ(df, p + "+asce_c548", .05), _succ(df, p + g["asce_c548,mpmcw"], .05)),
                (f"seed {s}: MPMC gate (walls only), clean regression", _succ(df, p), _succ(df, p + g["mpmcw"])),
            ]
            rows += [_cmp(n, y, x) for n, y, x in cmp]
            keys = [("core28_clean", c, 0), ("mpmc28_clean", p, 0), ("core28_5_c548", c + "+asce_c548", .05),
                    ("mpmc28_5_raw", p, .05), ("mpmc28_5_c548", p + "+asce_c548", .05)]
            keys += [(f"mpmc28_{lv}_{k}", p + g[k], lv) for k in KINDS for lv in (0.0, 0.05)]
            for key, ag, lv in keys:
                agg.setdefault(key, []).append(_succ(df, ag, lv).mean())
        for r, ph in zip(rows, stats.holm([r["p"] for r in rows])):
            r["p_holm"] = ph
        out["mpmc"] = {"chosen_conf": ch, "comparisons": rows, "means": {k: msd(v) for k, v in agg.items()},
                       "head_bytes_int4": json.load(open(os.path.join(R, "models/students/mpmc28_s0.pico.json")))
                       .get("mpmc_bytes_int4")}
        L += ["", "## MPMC (public test, 2,048 layouts per cell; Holm across all rows)", "",
              "| Comparison | Ref | Arm | Δ [95% CI] | +/− | p (Holm) |", "|---|---:|---:|---|---|---:|"]
        for r in rows:
            L.append(f"| {r['comparison']} | {100 * r['ref']:.1f}% | {100 * r['arm']:.1f}% | {100 * r['diff']:+.1f} pp "
                     f"[{100 * r['diff_ci95'][0]:+.1f}, {100 * r['diff_ci95'][1]:+.1f}] | +{r['gains']}/−{r['losses']} | {r['p_holm']:.2g} |")
    # ---- continual
    if os.path.exists(os.path.join(M, "eval_continual_public_test_dense.parquet")):
        dd = pd.read_parquet(os.path.join(M, "eval_continual_public_test_default.parquet"))
        dn = pd.read_parquet(os.path.join(M, "eval_continual_public_test_dense.parquet"))
        st = "models/finalists/ascent_core28_5k.pico"
        res = {"start": {"default": float(_succ(dd, st).mean()), "dense": float(_succ(dn, st).mean())}}
        rows = []
        for arm in ("naive", "ewc", "replay"):
            a = [f"models/students/cl_dense_{arm}_s{s}.pico" for s in SEEDS]
            res[arm] = {"default": msd([_succ(dd, x).mean() for x in a]), "dense": msd([_succ(dn, x).mean() for x in a])}
            if arm != "naive":
                for s in SEEDS:
                    nv = f"models/students/cl_dense_naive_s{s}.pico"
                    rows.append(_cmp(f"seed {s}: {arm} vs naive, default (retention)", _succ(dd, nv), _succ(dd, a[s])))
                    rows.append(_cmp(f"seed {s}: {arm} vs naive, dense (new task)", _succ(dn, nv), _succ(dn, a[s])))
        for s in SEEDS:
            nv = f"models/students/cl_dense_naive_s{s}.pico"
            rows.append(_cmp(f"seed {s}: naive vs start, default (forgetting)", _succ(dd, st), _succ(dd, nv)))
            rows.append(_cmp(f"seed {s}: naive vs start, dense (learning)", _succ(dn, st), _succ(dn, nv)))
        for r, ph in zip(rows, stats.holm([r["p"] for r in rows])):
            r["p_holm"] = ph
        res["comparisons"] = rows
        out["continual"] = res
        L += ["", "## Continual learning: default -> dense (public test, 2,048 layouts per world)", "",
              f"Start (ascent_core28_5k): default {100 * res['start']['default']:.1f}%, dense {100 * res['start']['dense']:.1f}%.", "",
              "| Arm | Default (old task) mean ± sd | Dense (new task) mean ± sd |", "|---|---|---|"]
        for arm in ("naive", "ewc", "replay"):
            L.append(f"| {arm} | {100 * res[arm]['default']['mean']:.1f} ± {100 * res[arm]['default']['sd']:.1f} | "
                     f"{100 * res[arm]['dense']['mean']:.1f} ± {100 * res[arm]['dense']['sd']:.1f} |")
        L += ["", "| Comparison | Ref | Arm | Δ [95% CI] | +/− | p (Holm) |", "|---|---:|---:|---|---|---:|"]
        for r in rows:
            L.append(f"| {r['comparison']} | {100 * r['ref']:.1f}% | {100 * r['arm']:.1f}% | {100 * r['diff']:+.1f} pp "
                     f"[{100 * r['diff_ci95'][0]:+.1f}, {100 * r['diff_ci95'][1]:+.1f}] | +{r['gains']}/−{r['losses']} | {r['p_holm']:.2g} |")
    # ---- families
    fam = {}
    for v in ("narrow", "survival", "explore", "keydoor", "continuous"):
        p = os.path.join(M, f"eval_family_{v}.parquet")
        if os.path.exists(p):
            df = pd.read_parquet(p)
            fam[v] = {a: {"success": float(g.success.mean()), "wins": int(g.success.sum()), "n": int(len(g)),
                          "ci95": list(stats.wilson(int(g.success.sum()), len(g)))}
                      for a, g in df.groupby("agent", sort=False)}
    out["families"] = fam
    json.dump(out, open(os.path.join(M, "extensions_summary.json"), "w"), indent=1)
    open(os.path.join(R, "reports", "generated", "EXTENSIONS.md"), "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L).encode("ascii", "replace").decode())


if __name__ == "__main__":
    {"freeze": freeze, "replicates": replicates, "mpmc": mpmc, "continual": continual, "summary": summary}[sys.argv[1]]()
