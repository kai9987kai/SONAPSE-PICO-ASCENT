# Executive summary: SONAPSE-PICO-ASCENT v0.1

Ultra-compact recurrent GridWorld agents: a reproduction, a distillation ladder, and a byte-budget sensory filter. Every number here comes from evidence files in `evidence/`. Result tables are generated in `reports/generated/`.

**Evidence labels:**
* **[R]** reproduced historical result
* **[N]** new ASCENT result, on the public test (2,048 layouts) or the locked final split (4,096 layouts, opened only after `evidence/manifests/FREEZE.json`)
* **[P]** provisional: single training seed or validation only

**Update (v0.2).** The v0.1 caveats are now addressed:
* 3 training seeds per finalist ([REPLICATES_REPORT.md](REPLICATES_REPORT.md));
* new environment families B, D, E, F and G ([CROSS_ENVIRONMENT_REPORT.md](CROSS_ENVIRONMENT_REPORT.md));
* MPMC predictive memory ([COGNITIVE_ARCHITECTURE_REPORT.md](COGNITIVE_ARCHITECTURE_REPORT.md));
* continual learning ([CONTINUAL_LEARNING_REPORT.md](CONTINUAL_LEARNING_REPORT.md)).

**Seed means over 3 seeds, locked final, clean:**

| Recipe | Clean success |
|---|---|
| core28_5k | 68.0 ± 0.8% |
| micro14_2k5 | 57.1 ± 3.9% |
| nano9_1k | 37.5 ± 3.2% |
| pico4_512 | 17.0 ± 6.9% |
| plus52_10k | 75.8 ± 1.2% |

* The core28 win over the historical student replicates on every seed.
* The micro14 win does *not*: seed 2 scores +0.7 pp, n.s.
* The MPMC prediction gate recovers +16–18 pp under noise but is weaker than the 548 B consensus gate.
* Default → dense fine-tuning showed no forgetting.

## Headline results

1. **[R] Both baselines reproduce exactly.** This covers the PICO-1 teacher (129,896 B) and Argon's 4,572 B student. All 13 historical counts match, and the original gate's filtered streams match on 18,101 of 18,101 steps. The teacher has 241,412 parameters, not the 219,092 that circulates with it.
2. **[N] A better sub-5 KB student.** `ascent_core28_5k` (4,888 B, GRU-28, PICO v1 INT4) scores **67.7%** clean on locked final against 52.1% for the original student. That is +15.6 pp [+13.8, +17.4], McNemar p≈1e-61. The teacher scores 80.1%.
3. **[N] Half the bytes, usually better** (2 of 3 training seeds; see the update above). `ascent_micro14_2k5` (2,480 B) scores **60.5%** on locked final against 52.1% for the 4,572 B original. That is +8.4 pp [+6.6, +10.3].
4. **[N] A Pareto ladder down to 444 B.** Locked-final clean success:

   | Model | Bytes | Clean success |
   |---|---:|---:|
   | ascent_pico4_512 | 444 | 25.0% |
   | ascent_nano9_1k | 955 | 35.1% |
   | ascent_micro14_2k5 | 2,480 | 60.5% |
   | ascent_core28_5k | 4,888 | 67.7% |
   | ascent_plus52_10k | 9,774 | 74.5% |
   | Teacher | 129,896 | 80.1% |

   The two models under 1 KB are *worse* than the 4.5 KB original student.
5. **[N] The sensory filter compressed 7.5×.** The ASCE compact gate (548 B of state against 4,112 B) gives **identical** outcomes to the original on the teacher at 0, 2.5, 5 and 10% noise (validation and public test). On validation it also matches for the original student at 0, 2.5 and 5%. At 420 B it still matches up to 5%. Below 292 B it degrades. With c548, `ascent_core28_5k` scores **56.8%** at 5% flip noise on locked final, against 12.1% unfiltered.
6. **[N] Noise-aware distillation works, but does not stack.** Training on corrupted streams with clean-stream targets lifts unfiltered 5% success from 12.1% to 36.3% (locked final). It costs 4.0 pp clean, and it makes the filtered result *worse* (50.7% against 56.8%).
7. **[P] Ablations** (validation, single seed):
   * **QAT is essential:** PTQ only costs −17.4 pp.
   * **INT2 at H=48 is harmful:** −12.7 pp.
   * **INT3 at H=37 matches INT4 at H=28.**
   * Causal-pruning initialisation, teacher-logit labels and longer DAgger were each **neutral**. This contradicts the prior expectation that causal initialisation matters once DAgger and QAT are in place.

## What did not work or was not done

* The filter assumes a static map. In the `dynamic` world it costs `ascent_core28_5k` 6.6 pp clean (69.3% → 62.7%, OOD split).
* PICO v2 models are dequantised to FP32 in the C runtime. Their *RAM* footprint is therefore larger than the v1 models: the 955 B nano model needs 7.3 KB of weight RAM. See [MEMORY_AUDIT.md](MEMORY_AUDIT.md).
* The following were not implemented: MPMC, microcircuits, local learning, continual learning, a learned filter, environment families D–G, multi-seed finalists, a WASM build, and microcontroller measurement. See [LIMITATIONS.md](LIMITATIONS.md).
