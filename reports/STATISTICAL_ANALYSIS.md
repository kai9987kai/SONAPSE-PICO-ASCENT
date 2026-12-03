# Statistical analysis

**Methods** (`src/ascent/stats.py`):
* **Wilson 95% intervals** for every success rate.
* **Paired comparisons on identical layouts:**
  * exact McNemar on discordant pairs (+gains/−losses);
  * paired bootstrap 95% CI on the difference in success.
* **Holm correction** within each family of comparisons: the ablation table, and the key-comparison table per split.

**Unit of analysis:** the layout (seed). Episodes are deterministic given the seed, the policy and the corruption RNG, so there is no within-layout replication.

**Variance *not* captured:** training-seed variance. Every model is one training run. A difference that is significant over layouts can still fail to replicate with a new training seed.

**Seed hygiene** (`src/ascent/splits.py`):
* Selection code calls `assert_selection_ok`, which only admits train/dev/validation seeds.
* The `locked_final` split raises `LeakageError` unless `evidence/manifests/FREEZE.json` lists the model's SHA-256. Pinned historical baselines are exempt, because they were not selected.
* FREEZE.json was written after the validation selection and before any test evaluation of the finalists.

## Key comparisons

This table is generated in `reports/generated/KEY_COMPARISONS.md`; the evidence is in `evidence/metrics/key_comparisons.json`.

| Split | Comparison | Δ [95% CI] | +/− | p (Holm) |
|---|---|---|---|---:|
| locked_final | core28_5k vs Argon student, clean | +15.6 pp [+13.8, +17.4] | +1075/−436 | 1e-61 |
| locked_final | micro14_2k5 vs Argon student, clean | +8.4 pp [+6.6, +10.3] | +920/−575 | 1.6e-18 |
| locked_final | plus52_10k vs core28_5k, clean | +6.8 pp [+5.2, +8.4] | +715/−435 | 4.1e-16 |
| locked_final | core28n vs core28, 5% raw | +24.2 pp [+22.5, +25.9] | +1207/−216 | 3e-166 |
| locked_final | core28n vs core28, clean | −4.0 pp [−5.7, −2.3] | +534/−699 | 2.9e-6 |
| locked_final | core28n+c548 vs core28+c548, 5% | −6.0 pp [−7.9, −4.2] | +631/−878 | 4.4e-10 |
| public_test | core28+c548 vs Argon student+original gate, 5% | +14.7 pp [+12.0, +17.4] | +550/−249 | 3.8e-26 |
| public_test | teacher+c548 vs teacher+original gate, 5% | 0.0 (identical) | +0/−0 | 1 |

Public test and locked final agree in direction and approximate size on every shared comparison.
