# Cognitive-architecture components

| Component in the brief | Status |
|---|---|
| **MPMC**, a minimal predictive memory core | **implemented and tested** (this report) |
| Connectome / region microcircuits | not implemented. SONAPSE-PICO P06 found it below a dense GRU at equal parameters. |
| Local / Hebbian learning rules | not implemented. There is no prior evidence of benefit at this scale. |
| Learned sensory filter | tested in two forms: noise-aware distillation ([ROBUSTNESS_REPORT.md](ROBUSTNESS_REPORT.md)) and the MPMC prediction gate below |

## MPMC: what was built

**Code:** `src/ascent/mpmc.py` and `train.py` (`w_pred`). **Campaign:** `configs/campaigns/extensions.yaml`.

* **Learned transition prediction.** A linear head reads the GRU state h_t and the chosen action a_t, and predicts the next 50 clean map bits. Its input is 28 + 4 = 32 values. It is trained jointly with the policy (BCE weight 0.5, using the core28 ladder recipe) and stored as INT4 per-row: **1,000 B** (`*.mpmc.npz`). The policy file is unchanged at 4,888 B.
* **Prediction-error gate.** At inference, a bit whose prediction is confident (|2p − 1| > c) and that disagrees with the observation is *corrected*; every other bit is *accepted*. Variants:
  * `mpmc`: all 50 bits;
  * `mpmcw`: wall bits only;
  * either one combined with the c548 consensus gate, which runs first.
* **Threshold choice.** c was chosen on dev (256 layouts, 5% flip noise, mean over 3 seeds) from {0.7, 0.8, 0.9, 0.95, 0.99}. Every variant chose c = 0.99, the highest value tested. Dev scores rise monotonically with c (`evidence/metrics/mpmc_conf.json`).
* **Seeds.** Three training seeds of the MPMC-trained student, each compared with the core28 student of the same seed. Evaluation used the public test (2,048 layouts). Results are in `reports/generated/EXTENSIONS.md`.

## Results [N] (public test; Holm-corrected over the whole table)

| Question | Seed 0 | Seed 1 | Seed 2 | Verdict |
|---|---|---|---|---|
| Does the prediction loss improve the policy? (clean) | −9.1 pp (p 3e-11) | −0.8 pp (n.s.) | −0.1 pp (n.s.) | **No.** Neutral to harmful. |
| …under 5% noise with c548? | −8.5 pp | +0.7 pp | +0.3 pp | **No** |
| Does the MPMC gate (all bits, c=0.99) help with no other filter? (5%) | 10.7 → 29.1% | 11.6 → 29.3% | 13.2 → 29.3% | **Yes**, +16 to +18 pp, p < 1e-40 for each seed |
| Is it as good as the 548 B consensus gate? | 29.1% vs 48.5% | 29.3% vs 58.0% | 29.3% vs 57.0% | **No.** About half the benefit, with about 2× the bytes. |
| Does adding MPMC (walls) to the consensus gate help? | −0.6 pp | −0.3 pp | +0.4 pp | **Neutral** |

## The closed-loop failure that the brief warned about

With thresholds below 0.99, the all-bit gate is **catastrophic**: 0.3–6% success at 5% noise, against about 13% raw. The diagnosis (`mpmc28_s0`, dev, clean input) is:

* on clean input the predictor is 88.5% accurate per bit, against 85.2% for copying the last frame;
* only 0.9% of its confident bits are wrong.

But the wrong ones are disproportionately **resources appearing at the edge of the view**. The predictor confidently says "no resource there" and erases genuinely new information, so the agent stops finding targets. This is the "stale predictions dominating genuine observations" failure mode from the brief, and the same pattern as RECURSION and ONEIRIS (good prediction accuracy, bad closed-loop control).

Restricting correction to walls avoids the erasure but brings no gain. Raising c to 0.99 turns the gate into a rarely firing corrector, which is where its benefit appears.

## Conclusion

A 1 KB learned transition model can act as a weak sensory gate. It recovers about a third of the noise gap without any consensus memory. A hand-designed 548 B consensus counter is still better on every measure, and the two do not stack. Predictive auxiliary training did not improve the policy itself. Still untested from the MPMC list: uncertainty-aware state estimates beyond the confidence threshold, event-based memory, compressed episodic traces, and a C port of the MPMC gate (Python only).
