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

Each finalist recipe has 3 training seeds (`metrics/eval_replicates_*`). The pilot-ladder ablations are single-seed. Confidence intervals cover layout sampling. See `reports/LIMITATIONS.md` and `reports/REPLICATES_REPORT.md`.

Also included as v0.2 evidence:

* `metrics/eval_family_*` for environment families B, D, E, F and G;
* `metrics/eval_mpmc_*` and `mpmc_conf.json` for the MPMC gate;
* `metrics/eval_continual_*` for continual learning;
* `metrics/extensions_summary.json`, which summarises all of these.

v0.3 evidence (in development, not yet frozen) adds the following:

* `metrics/runtime_interop*.json`: PTRC cross-runtime verification;
* `metrics/runtime_memory_v03.json`: memory and latency by execution mode;
* `metrics/runtime_parity_v03.json` and `metrics/reproduction_v03.json`: offline reruns, with historical results unchanged;
* `metrics/c99_portability_v03.json`;
* `metrics/eval_v03_asce_big17.*`: exploratory, dev split;
* `external/`: the upstream `f1cea07` integration and the Argon replication record;
* `certificates/REPRODUCIBILITY_v03.json`;
* `traces/*.ptrc`.
