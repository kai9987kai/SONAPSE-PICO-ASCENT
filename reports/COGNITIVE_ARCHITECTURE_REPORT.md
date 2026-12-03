# Cognitive-architecture components (MPMC, microcircuits, local learning)

**Status: not implemented in this release.** This report records the decision and the reasons so nothing here is mistaken for a result.

| Component in the brief | Status | Reason |
|---|---|---|
| Minimal predictive memory core (MPMC) | not implemented | Prior SONAPSE work found good short-horizon prediction that did not transfer to closed-loop control (RECURSION; ONEIRIS imagined planning 55/96 vs reactive 96/96). Building it would only be justified alongside a closed-loop test, and compute went to the distillation ladder and filter instead. |
| Connectome / region microcircuits | not implemented | SONAPSE-PICO P06 found the region connectome below a dense GRU at equal parameters. |
| Local / Hebbian learning rules | not implemented | No prior evidence of benefit at this scale. Would need its own campaign. |
| Learned sensory filter (in-network invariant) | partially tested | Noise-aware distillation (`core28_v1_noise`) is the closest test: the student is asked to become robust internally, without an external gate. See `ROBUSTNESS_REPORT.md`. |

No claim in any ASCENT report depends on these components.
