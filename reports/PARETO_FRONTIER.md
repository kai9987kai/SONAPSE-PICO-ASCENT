# Pareto frontier: bytes against success

Interactive version: `web/index.html` (Pareto tab). Data: `evidence/metrics/pareto.json`.

| Model | File bytes | Public test clean (2,048) | Locked final clean (4,096) | Locked final 5% + c548 |
|---|---:|---:|---:|---:|
| ascent_pico4_512 | 444 | 26.9% | 25.0% | 22.0% |
| ascent_nano9_1k | 955 | 35.8% | 35.1% | 27.6% |
| ascent_micro14_2k5 | 2,480 | 61.0% | 60.5% | 50.5% |
| Argon student (historical) | 4,572 | 51.1% | 52.1% | 41.6% |
| ascent_core28_5k | 4,888 | 69.0% | 67.7% | 56.8% |
| ascent_core28n_5k | 4,888 | 66.2% | 63.6% | 50.7% |
| ascent_plus52_10k | 9,774 | 74.4% | 74.5% | 61.9% |
| PICO-1 teacher | 129,896 | 79.3% | 80.1% | 69.7% |
| MapperExpert (non-learned algorithm) | – | 96.4% | – | – |

* **Frontier:** pico4 → nano9 → micro14 → core28 → plus52 → teacher.
* The historical student is dominated: micro14 is smaller and better.
* At 2,480 B, ASCENT keeps 75% of the teacher's clean success (60.5/80.1) with 1.9% of its bytes.
* At 4,888 B it keeps 85%.

**Caveat: file bytes are not RAM bytes.** v2 models (pico4, nano9, plus52) currently run from FP32 weights in C. See [MEMORY_AUDIT.md](MEMORY_AUDIT.md).
