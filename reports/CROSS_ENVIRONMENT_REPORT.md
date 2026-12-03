# Cross-environment (in-family OOD variants)

**Evidence:** `evidence/metrics/eval_ood_{big15,dense,dynamic}.json`. These use the OOD split, 512 layouts each. The finalists were never trained or selected on these worlds. The table below covers in-family variants (size, density, stationarity). The new families B, D, E, F and G are in the second section.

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


## New environment families (zero-shot transfer)

**Code:** `src/ascent/families.py`. **Evidence:** `evidence/metrics/eval_family_*.parquet`. These use the OOD split, 512 layouts each, clean observations.

Every family keeps the 55-dimensional observation and the 4-action interface. Each class documents where the *semantics* differ. No model was trained or selected on these worlds, so these are transfer tests.

| Family | Variant | What changes |
|---|---|---|
| B | `narrow` | The 5×5 view's outer ring is blanked, so only the 3×3 centre is real. |
| D | `survival` | Energy budget (22 to start, −1 per step, +10 per resource). Hazards look like walls, and entering one fails the episode. |
| E | `explore` | One resource placed at BFS distance ≥ 10 on a 15×15 map. |
| F | `keydoor` | Ordered targets, only the current one visible. The final goal sits behind a door that opens when the key is collected. |
| G | `continuous` | A continuous point mass. Actions are accelerations with damping and collision. This is a separate experiment, because the action semantics differ. |

| Agent | B narrow | D survival | E explore | F key-door | G continuous |
|---|---:|---:|---:|---:|---:|
| teacher | 3.3% | 63.5% | 94.9% | 57.6% | 73.4% |
| expert | 11.3% | 87.9% | 100.0% | 58.2% | 82.0% |
| student | 4.1% | 37.7% | 73.4% | 39.3% | 46.7% |
| ascent_plus52_10k | 9.0% | 56.6% | 91.6% | 49.2% | 65.8% |
| ascent_core28_5k | 7.8% | 52.7% | 85.7% | 47.5% | 61.5% |
| ascent_core28n_5k | 14.1% | 51.0% | 89.1% | 46.3% | 37.9% |
| ascent_micro14_2k5 | 14.6% | 46.3% | 85.4% | 40.4% | 56.8% |
| ascent_nano9_1k | 10.4% | 20.1% | 56.8% | 20.7% | 30.7% |
| ascent_pico4_512 | 9.8% | 13.9% | 33.4% | 14.1% | 22.1% |
| heuristic | 7.4% | 8.4% | 49.2% | 8.2% | 17.0% |
| random | 0.2% | 0.0% | 7.8% | 0.0% | 0.0% |

In survival every failure is a death (a hazard or exhausted energy). No episode timed out. The explore family is close to ceiling for agents of 4.9 KB and larger. It is too easy to separate the best agents and should be made harder in a later version.

**Findings:**

* **The byte ladder's ordering transfers.** Within the ASCENT ladder, success rises with size in D, E, F and G.
* **ascent_core28_5k beats the historical student everywhere except B:**

  | Family | core28_5k | Historical student |
  |---|---:|---:|
  | D survival | 52.7% | 37.7% |
  | E explore | 85.7% | 73.4% |
  | F key-door | 47.5% | 39.3% |
  | G continuous | 61.5% | 46.7% |
  | B narrow | 7.8% | 4.1% |

  In B every learned agent is near the floor.
* **Students can beat the teacher under one specific perturbation.** With a restricted field of view (B), micro14 (14.6%) and core28n (14.1%) beat the teacher (3.3%), and they exceed the expert (11.3%). Absolute success is very low, so this answers secondary question 5 ("yes, in this case") only weakly.
* **Noise-aware training hurts continuous control.** core28n scores 37.9% on G against 61.5% for core28. That is consistent with it having learned to distrust observations that change quickly.
* **No family-specific training was done.** These numbers measure transfer, not what a compact agent could learn in each family.
