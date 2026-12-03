# Baseline reproduction

**Status: reproduced.** Every historical count below was recomputed from the hash-pinned artifacts with ASCENT's own environment and harness, and each one matches the published figure exactly. Evidence is in `evidence/metrics/reproduction.json`. To regenerate it, run `python -m ascent.reproduce --baseline all`.

## Artifacts

| Artifact | Bytes | SHA-256 | Source | Redistributed? |
|---|---:|---|---|---|
| PICO-1 teacher (GRU-256, v1 INT4) | 129,896 | `96d2bff1…dfc12a5` | SONAPSE-PICO @ fce93a2 (MIT) | yes |
| Argon sub-5 KB student (GRU-24, v1 INT4) | 4,572 | `823a94f9…fe48399d` | village-world @ 3630c6d (no licence stated) | **no**: fetched and hash-checked at runtime by `ascent.agents.fetch_baselines()` |

## Historical counts (exact match)

| Count | Teacher | Student |
|---|---:|---:|
| TEST0, 200 layouts, clean | 166 | 92 |
| TEST0 + 100k, 128 layouts, clean | 100 | 77 |
| Fresh 256, clean | 201 | 141 |
| Fresh 256, 5% flip noise | 24 | 35 |
| Fresh 256, 5% noise + original gate | 187 | 121 |
| Gate activations, fresh 256 noisy / clean | 256 / 0 | 256 / 0 |
| Replay 200, 5% noise, without → with gate | 17 → 147 | – |

Reference agents on the fresh 256 layouts:

| Agent | Clean | 5% noise |
|---|---|---|
| MapperExpert (non-privileged) | 241/256 = 94.1% [90.6, 96.4] | 50/256 = 19.5% |
| OracleBFS (privileged; reference only) | 256/256 | – |
| Heuristic | 13.3% | 5.1% |
| Random | 0% | 0% |

## Filter parity

The original wrapper is pinned, and only its class AST is executed. ASCENT's `OriginalGate` produces identical filtered vectors on 18,101 of 18,101 steps: 128 episodes each at 0%, 5% and 10% noise. Actions and traces are identical too.

## Corrections to the record

1. **Parameter count.** The teacher has **241,412** values, which is the standard dense GRU formula. The figure 219,092 that circulates with it is 22,320 lower and matches no subset we could identify.
2. **Gate activation counting.** "0/256 clean activations" holds only when the count stops at episode end. A harness that keeps stepping finished episodes, as the original evaluator does, reports spurious activations. ASCENT counts active steps only.
3. **Causal ranking.** The top-5 causal-logit units reproduce as the same set {62, 6, 86, 203, 217}. Ranks 3 and 4 come out swapped (86 before 203). This requires episode-major calibration order, which matches Argon's script.
