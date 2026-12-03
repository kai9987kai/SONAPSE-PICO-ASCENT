---
license: mit
tags:
- evaluation
- tiny-ml
- reproducibility
pretty_name: SONAPSE-PICO-ASCENT evidence
---

# SONAPSE-PICO-ASCENT evidence

This is the complete evidence trail for the SONAPSE-PICO-ASCENT v0.1 release (<https://github.com/kai9987kai/SONAPSE-PICO-ASCENT>). It holds per-episode results, generated tables, narrative reports and manifests.

## Contents

* `metrics/eval_*.parquet` (plus `.csv` and `.json` summaries). Each row is one episode: split, variant, agent spec, corruption kind and level, seed, success, collected, number of resources, steps, layout fingerprint, and gate activations. The evaluations are:
  * `eval_validation_selection`: finalist selection;
  * `eval_public_test_final`: 2,048 layouts;
  * `eval_locked_final`: 4,096 layouts, run after `manifests/FREEZE.json`;
  * `eval_ood_{big15,dense,dynamic}`;
  * `eval_ablation_standard`;
  * `eval_dev_screen1`.
* `metrics/robustness_public_test.*`: 7 corruption mechanisms × 8 levels.
* `metrics/filter_budget.json`: gate state size against success.
* `metrics/runtime_parity.json`: Python versus C, per step.
* `metrics/reproduction.json`: historical counts.
* `metrics/key_comparisons.json`: paired McNemar tests with Holm correction.
* `metrics/c99_f16_bias_bug.json`: evidence of the upstream runtime bug.
* `ablations/ablation_standard.json`: the evidence matrix.
* `manifests/`: campaign ledger and FREEZE.json (finalist SHA-256s and the selection rule).
* `reports/`, `docs/`: narrative reports, limitations, negative results, and source provenance.

## Splits

Seed ranges are disjoint and defined in `src/ascent/splits.py`:

| Split | Seeds |
|---|---|
| validation | 1,500,000+ |
| public_test | 2,600,000+ |
| ood | 2,700,000+ |
| locked_final | 3,200,000+ |

Layouts are regenerated deterministically from seeds by the GridWorld in the code repository, so no layout data is stored here.

## Caveats

Every model is a single training seed. Confidence intervals cover layout sampling only. See `reports/LIMITATIONS.md`.
