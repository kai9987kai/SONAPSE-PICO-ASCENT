# Continual learning

**Status: not run.** ASCENT students are trained offline and frozen, and nothing adapts at deployment.

* **What was measured instead.** The `dynamic` world variant toggles walls mid-episode (t=15, k=3). This tests whether a frozen policy, and the filter, cope with non-stationarity *within* an episode. Results are in `ROBUSTNESS_REPORT.md` and `CROSS_ENVIRONMENT_REPORT.md`.
* **The relevant negative.** The consensus gate assumes the map is static, and it fires on 220–235 of 256 *clean* dynamic layouts. For the original student, this costs 133 → 118 clean wins (−15). For the teacher it costs 198 → 196.
* **Candidate for future work.** Importance-weighted protection (SONAPSE-central Campaign II, priority 1) is the best-supported mechanism for later sequential-task training. See `FUTURE_RESEARCH.md`.
