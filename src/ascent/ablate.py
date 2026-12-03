"""Ablation campaign: train (via the campaign manager, resumable) then evaluate on the validation split.

    python -m ascent.ablate --campaign standard [--n 512] [--skip-train]

Each comparison is a paired McNemar test on identical validation layouts against its reference arm, Holm-adjusted
across the campaign, and classified into the evidence matrix:
  Supported (p_holm < 0.05, gain) / Harmful (p_holm < 0.05, loss) / Promising but unconfirmed (gain >= 3 pp, n.s.) /
  Neutral (|diff| < 3 pp, n.s.) / Inconclusive (otherwise). Single training seed: every label is provisional.
"""
from __future__ import annotations

import argparse
import json
import os

from . import campaign, evaluate, splits, stats

# (arm id, reference id, mechanism, condition) ; ids are model files under models/students/ or agent specs
STANDARD = [
    ("abl_init_random", "core_s0", "Causal-unit pruning + ridge initialisation (removed)", "clean"),
    ("abl_no_dagger", "core_s0", "On-policy DAgger (removed: behaviour cloning only)", "clean"),
    ("abl_ptq_only", "core_s0", "Quantisation-aware training (removed: PTQ only)", "clean"),
    ("core_teacherlabel_s0", "core_s0", "Teacher-logit labels instead of MapperExpert labels", "clean"),
    ("core28_v1", "core_s0", "Longer DAgger (8 rounds x 1024 vs 6 x 768)", "clean"),
    ("core28_v1_noise", "core28_v1", "Noise-aware distillation (clean-stream targets)", "noise0.05"),
    ("core28_v1_noise", "core28_v1", "Noise-aware distillation, clean regression", "clean"),
    ("core37_v2i3", "core28_v1", "PICO v2 INT3 at H=37 vs v1 INT4 at H=28 (same budget)", "clean"),
    ("core48_v2i2", "core28_v1", "PICO v2 INT2 at H=48 vs v1 INT4 at H=28 (same budget)", "clean"),
    ("core28_v1+asce_c548", "core28_v1+asce_original", "Compact 548 B gate vs original 4,112 B gate", "noise0.05"),
    ("core28_v1+asce_c548", "core28_v1", "Compact gate vs no filter", "noise0.05"),
    ("core28_v1_noise+asce_c548", "core28_v1_noise", "Filter on top of noise-aware student", "noise0.05"),
    ("core28_v1+asce_c548", "core28_v1", "Compact gate, clean regression", "clean"),
]


def spec(x):
    pol, _, f = x.partition("+")
    if pol in ("teacher", "student", "expert"):
        return x
    return f"models/students/{pol}.pico" + (f"+{f}" if f else "")


def classify(diff, p_holm):
    if p_holm < 0.05:
        return "Supported" if diff > 0 else "Harmful"
    if diff >= 0.03:
        return "Promising but unconfirmed"
    if abs(diff) < 0.03:
        return "Neutral"
    return "Inconclusive"


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.ablate")
    ap.add_argument("--campaign", default="standard")
    ap.add_argument("--n", type=int, default=512)
    ap.add_argument("--skip-train", action="store_true")
    a = ap.parse_args(argv)
    if not a.skip_train:
        campaign.main(["--profile", "pilot", "--resume"])
    arms = STANDARD
    agents_needed = sorted({spec(x) for arm in arms for x in arm[:2]})
    missing = [s for s in agents_needed if not os.path.exists(os.path.join(splits.ROOT, s.partition("+")[0]))
               and s.partition("+")[0] not in ("teacher", "student")]
    if missing:
        raise SystemExit(f"missing trained models: {missing}")
    df, _ = evaluate.evaluate(agents_needed, "validation", a.n, noises=(0.0, 0.05), tag=f"ablation_{a.campaign}")
    rows = []
    for arm, ref, mech, cond in arms:
        lvl = 0.0 if cond == "clean" else 0.05
        g = df[df.level == lvl]
        x = g[g.agent == spec(arm)].sort_values("seed").success.values
        y = g[g.agent == spec(ref)].sort_values("seed").success.values
        gains, losses, p = stats.mcnemar_exact(y, x)
        d, lo, hi = stats.paired_diff_ci(y, x)
        rows.append({"mechanism": mech, "arm": arm, "reference": ref, "condition": cond, "n": len(x),
                     "arm_success": float(x.mean()), "ref_success": float(y.mean()), "diff": d, "diff_ci95": [lo, hi],
                     "gains": gains, "losses": losses, "mcnemar_p": p})
    for r, ph in zip(rows, stats.holm([r["mcnemar_p"] for r in rows])):
        r["mcnemar_p_holm"] = ph
        r["evidence"] = classify(r["diff"], ph)
    out = os.path.join(splits.ROOT, "evidence", "ablations", f"ablation_{a.campaign}.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    json.dump({"split": "validation", "n": a.n, "training_seeds_per_arm": 1, "rows": rows}, open(out, "w"), indent=1)
    for r in rows:
        print(f"{r['evidence']:27s} {r['mechanism'][:60]:60s} {100 * r['ref_success']:5.1f} -> {100 * r['arm_success']:5.1f} "
              f"(+{r['gains']}/-{r['losses']}, p_holm={r['mcnemar_p_holm']:.3g})")


if __name__ == "__main__":
    main()
