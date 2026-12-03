# Training-seed replicates

**What changed.** Every finalist recipe was re-trained with training seeds 1 and 2 (`configs/campaigns/replicates.yaml`). Seed 0 is the frozen finalist.

* All 12 replicates are reported. None was selected.
* Their SHA-256s were added to `evidence/manifests/FREEZE.json` (`replicates_frozen_at`) before any public-test or locked-final evaluation.

**Evidence:**
* `evidence/metrics/eval_replicates_{public_test,locked_final}.parquet`
* `evidence/metrics/extensions_summary.json`
* `evidence/metrics/replicates_vs_student.json`

The table is generated in `reports/generated/EXTENSIONS.md`.

## Mean ± sd over 3 training seeds [min, max], locked final (4,096 layouts)

| Recipe | Bytes | Clean | 5% flip + c548 | 5% flip, no filter |
|---|---:|---|---|---|
| ascent_plus52_10k | 9,774 | 75.8 ± 1.2 [74.5, 76.7] | 63.2 ± 1.2 | 9.9 ± 0.5 |
| ascent_core28_5k | 4,888 | **68.0 ± 0.8** [67.4, 68.9] | **56.1 ± 0.6** | 12.1 ± 0.3 |
| ascent_core28n_5k | 4,888 | 61.5 ± 2.5 [58.7, 63.6] | 47.0 ± 4.1 | **33.6 ± 3.8** |
| ascent_micro14_2k5 | 2,480 | 57.1 ± 3.9 [52.8, 60.5] | 46.1 ± 4.3 | 11.5 ± 0.5 |
| ascent_nano9_1k | 955 | 37.5 ± 3.2 [35.1, 41.1] | 30.8 ± 3.8 | 10.0 ± 0.6 |
| ascent_pico4_512 | 444 | 17.0 ± 6.9 [12.7, 25.0] | 14.9 ± 6.2 | 7.4 ± 1.7 |
| *Argon student (one artifact)* | 4,572 | 52.1 | 41.6 | 11.2 |

Public-test means agree with these to within 1.3 pp everywhere.

## What survives replication

* **Holds for every seed:** `ascent_core28_5k` beats the historical student. The gain is +15.4 to +16.8 pp on locked final, with Holm p < 1e-60 for each seed. Seed spread is small (sd 0.8 pp). This is the release's most robust result.
* **Holds for every seed:** the compact gate (`+c548`) lifts every recipe at 5% noise, and noise-aware training (`core28n`) triples unfiltered noisy success (33.6% against 12.1%).
* **Does *not* hold for every seed:** `ascent_micro14_2k5` beating the historical student.

  | Seed | Gain on locked final | p_holm |
  |---|---|---|
  | 0 | +8.4 pp | 2e-18 |
  | 1 | +6.0 pp | 1e-9 |
  | 2 | +0.7 pp | 0.55 |

  The claim should read "usually better at 54% of the bytes", not "better".
* **The seed-0 finalists were often the luckiest seed.** For micro14, nano9 and pico4, seed 0 was the best or near-best of three. pico4 seed 0 scored 25.0% against 12.7% and 13.2% for the other seeds. The single-seed numbers in the v0.1 reports overstate the sub-3 KB rungs. Use the means above.
* **Seed variance grows as models shrink:** clean sd is 0.8 pp at 4.9 KB, 3–4 pp at 1–2.5 KB, and 6.9 pp at 444 B.

## Remaining limitation

Three seeds give a usable spread, not a precise one. The sd values themselves are uncertain by about ±50%.
