# Robustness

**Evidence:**
* `evidence/metrics/robustness_public_test.json`: public test, 256 layouts per cell, 7 corruption mechanisms × 8 levels.
* `evidence/metrics/filter_budget.json`: validation, 256 layouts.
* `evidence/metrics/eval_public_test_final.json` and `eval_locked_final.json`.

Generated tables are in `reports/generated/ROBUSTNESS.md` and `FILTER_BUDGET.md`.

## 1. Filter byte budget [N] (teacher policy, validation, wins/256)

| Filter | State B | Clean | 2.5% | 5% | 10% |
|---|---:|---:|---:|---:|---:|
| none | 0 | 200 | 79 | 20 | 7 |
| original (Argon) | 4,112 | 200 | 188 | 174 | 132 |
| c1060 (T16, 8-bit) | 1,060 | 200 | 188 | 174 | 132 |
| **c548 (T16, 4-bit)** | **548** | 200 | 188 | 174 | 132 |
| c420 (T16, 3-bit) | 420 | 200 | 188 | 174 | 126 |
| c292 (T16, 2-bit) | 292 | 200 | 174 | 153 | 86 |
| c164 | 164 | 200 | 139 | 77 | 22 |
| c100 | 100 | 200 | 135 | 73 | 25 |

**The 2,048 B target is met with a large margin.** The c548 gate is outcome-identical to the original on the teacher at every level measured, here and on the 2,048-layout public test (68.0% = 68.0%). No filter changes any clean outcome in the static world, because they never activate there.

## 2. Filtered finalists at 5% flip noise (locked final, 4,096 layouts)

| Agent | Declared agent bytes* | Success |
|---|---:|---:|
| teacher + c548 | 139,988 | 69.7% |
| ascent_plus52_10k + c548 | 70,884 | 61.9% |
| **ascent_core28_5k + c548** | **6,266** | **56.8%** |
| ascent_core28n_5k + c548 | 6,266 | 50.7% |
| ascent_micro14_2k5 + c548 | 3,137 | 50.5% |
| Argon student + c548 | 5,312 | 41.6% |
| ascent_nano9_1k + c548 | 8,104 | 27.6% |
| ascent_pico4_512 + c548 | 3,684 | 22.0% |
| ascent_core28_5k, no filter | 5,718 | 12.1% |

\*Declared agent bytes = runtime weight RAM + neural state + scratch + filter state (see `MEMORY_AUDIT.md`). v2 models count FP32 weight RAM.

On public test, `ascent_core28_5k + c548` (57.0%) beats Argon's student with its original gate (42.3%) by +14.7 pp [+12.0, +17.4], and the ASCENT agent uses fewer declared bytes (6,266 against 8,876).

## 3. Noise-aware distillation [N]

| Locked final | Clean | 5% raw | 5% + c548 |
|---|---:|---:|---:|
| ascent_core28_5k | 67.7% | 12.1% | 56.8% |
| ascent_core28n_5k (noise-aware) | 63.6% | 36.3% | 50.7% |

* Noise-aware training triples unfiltered noisy success.
* It costs 4.0 pp clean (p_holm 2.9e-6).
* It is 6.0 pp *worse* than the plain student once the filter is added (p_holm 4.4e-10).

**Use one mechanism or the other, not both.**

## 4. Other corruption mechanisms (public test, AURC over 0–30%)

| Agent | flip | burst | sticky | dropout | featdrop | stale | bias |
|---|---:|---:|---:|---:|---:|---:|---:|
| teacher | 0.075 | 0.523 | 0.122 | 0.712 | 0.748 | 0.758 | 0.574 |
| student | 0.065 | 0.392 | 0.099 | 0.417 | 0.452 | 0.478 | 0.370 |
| teacher+asce_c548 | 0.373 | 0.669 | 0.449 | 0.704 | 0.695 | 0.732 | 0.544 |
| student+asce_c548 | 0.248 | 0.465 | 0.309 | 0.415 | 0.433 | 0.491 | 0.329 |
| ascent_core28_5k | 0.082 | 0.482 | 0.116 | 0.634 | 0.601 | 0.665 | 0.503 |
| ascent_core28_5k+asce_c548 | 0.337 | 0.592 | 0.383 | 0.605 | 0.603 | 0.645 | 0.453 |
| ascent_core28n_5k | 0.191 | 0.507 | 0.176 | 0.572 | 0.565 | 0.554 | 0.420 |

Highlights:
* The gate helps a great deal against **flip** and **sticky** noise, which are sporadic and disagree with the stable map.
* It helps against **burst**.
* It gives little or nothing against **dropout**, **feature-drop** and **stale** frames. Those keep observations self-consistent, so the gate never fires and the student already tolerates them.
* It is **mildly harmful** against **bias**. At 20–30% bias the filtered core student falls below the unfiltered one (32.8% vs 44.1% at 20%), because a persistent bias wins the majority vote and is locked in.
