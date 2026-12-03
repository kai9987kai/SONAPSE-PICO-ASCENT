# Cross-environment (in-family OOD variants)

**Evidence:** `evidence/metrics/eval_ood_{big15,dense,dynamic}.json`. These use the OOD split, 512 layouts each. The finalists were never trained or selected on these worlds. Environment families D–G from the brief were **not** implemented. These variants change size, density and stationarity only.

| Agent | big15 clean | big15 5%+c548 | dense clean | dense 5%+c548 | dynamic clean | dynamic 5%+c548 |
|---|---:|---:|---:|---:|---:|---:|
| teacher | 76.4% | 66.6% | 61.9% | 50.8% | 80.3% | 67.2% |
| Argon student | 44.7% | – | 35.4% | – | 50.6% | – |
| ascent_plus52_10k | 66.2% | – | 53.1% | – | 74.8% | – |
| ascent_core28_5k | 65.0% | 50.4% | 48.0% | 37.9% | 69.3% | 53.3% |
| ascent_core28n_5k | 57.0% | (raw 30.3%) | 46.9% | (raw 26.0%) | 62.3% | (raw 37.3%) |
| ascent_micro14_2k5 | 56.6% | – | 40.0% | – | 60.2% | – |
| ascent_nano9_1k | 25.4% | – | 18.0% | – | 36.1% | – |
| ascent_pico4_512 | 14.3% | – | 11.1% | – | 26.0% | – |

* The size ordering of the ladder holds in every variant.
* `ascent_core28_5k` keeps its lead over the original student everywhere: +20 pp on big15, +13 pp on dense.
* Dense maps hurt every agent most.
* **Dynamic world, clean:** the filter costs `ascent_core28_5k` 69.3% → 62.7% and the teacher 80.3% → 77.9%, because toggled walls look like noise to a static-map gate. See `LIMITATIONS.md` §3.
