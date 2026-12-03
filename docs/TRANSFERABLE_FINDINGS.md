# Transferable findings from prior work

Each item gives the prior evidence and what ASCENT did with it. "Transferred" means the technique was used. "Tested" means ASCENT measured it again here.

| Prior finding (source) | Strength of prior evidence | ASCENT decision |
|---|---|---|
| Causal (ablation) importance beats magnitude for pruning GRU units, before and after fine-tuning (SONAPSE-PICO P09, GRU-64, 1 seed) | exploratory | Transferred and tested: `compress.rank_scores` (6 rankers), student initialisation ablation |
| INT4 needs QAT; PTQ loses ~6 pp at GRU-64 (SONAPSE-PICO P10) | exploratory | Transferred and tested: `abl_ptq_only` |
| Extra bytes beyond ~130 KB bought nothing; the limiter is imitation quality (SONAPSE-PICO Q10) | exploratory | Motivated more DAgger data and the stronger MapperExpert labels rather than larger models |
| Invariant-gated consensus filter turns 24/256 → 187/256 under 5% noise with 0 clean regressions (Argon; replicated by Astra) | independently replicated | Reproduced exactly, then compressed (ASCE compact) |
| Causal pruning + ridge + DAgger + BPTT gives a 4,572 B student at 46% TEST0 (Argon; replicated by Astra) | independently replicated | Reproduced. Used as the baseline to beat. |
| Region connectome below GRU at equal parameters (SONAPSE-PICO P06) | exploratory | Connectome microcircuits deprioritised (not implemented) |
| Procrustes hidden-state KD indistinguishable from shuffled controls (SONAPSE-PICO P03/P04) | exploratory null | Hidden-state KD not used in finalists |
| Recurrent prediction successes did not transfer to closed-loop control (SONAPSE-RECURSION). Imagined planning 55/96 vs reactive 96/96 (SONAPSE-ONEIRIS). | replicated within programme | Predictive memory (MPMC) not implemented in this release. The risk is documented rather than built. |
| Importance-based protection is the best-supported continual-learning mechanism (SONAPSE-central Campaign II, priority 1) | 8+8 seeds, synthetic | Candidate for future continual-learning work; not run here |
| Generic grafting, global scaling, ordinary replay have insufficient evidence (Campaign II) | cross-programme review | Not used |
