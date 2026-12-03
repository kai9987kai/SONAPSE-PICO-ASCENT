# Review of prior negative results

ASCENT's own negative results are in [reports/NEGATIVE_RESULTS.md](../reports/NEGATIVE_RESULTS.md). This file reviews earlier ones that shaped the design.

1. **Sensor noise breaks every learned PICO policy.** Teacher 9.8%, expert 17.8% at 5% flips (SONAPSE-PICO Q3). Argon's gate fixes most of this for the teacher. ASCENT asks whether that fix can be made small and whether a student can learn it internally.
2. **Retention target missed.** PICO reached 80.7/94.3 = 85.6% of the expert (SONAPSE-PICO Q3). The expert is still the strongest non-privileged agent here, so ASCENT uses it as a label source.
3. **Connectome structure did not help** (P06), and Procrustes KD was null (P03/P04). Neither is used.
4. **Closed-loop failure of predictive models** (RECURSION, ONEIRIS). Short-horizon prediction was good, but long rollouts drift and degrade action. This is the main reason MPMC was not prioritised.
5. **Campaign II process failures.** Probes that launched workloads, repeated seed labels and overwritten filenames all limited inference. ASCENT's response: deterministic config-hashed run ids, an append-only ledger, no `--help` probes, per-run output paths.
6. **The 219,092-parameter claim** in Argon's script and paper does not match the released teacher (241,412 values, dense GRU). ASCENT reports the exact count.
7. **"Gate activated 0/256 clean."** This holds when counting active steps only. A harness that keeps feeding finished episodes (as the original evaluator does) sees spurious activations after the episode ends. ASCENT counts only active steps and documents the difference.
