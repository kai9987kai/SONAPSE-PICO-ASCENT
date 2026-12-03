# Causal pruning (CCFRE rankers)

**Evidence:** `evidence/metrics/ccfre_rankings.json` and `evidence/ablations/ablation_standard.json`. **Code:** `src/ascent/compress.py`.

## Rankers

Seven rankers score the teacher's 256 GRU units on 3,000 calibration steps from clean teacher rollouts (seeds 0..1199, episode-major):

* random
* magnitude
* activation
* causal_logit (ablation effect on logits)
* causal_action (ablation effect on argmax)
* taylor
* combined

The top-H units initialise the student's recurrent weights. The input and head weights are then fitted by ridge reconstruction of the teacher's logits.

## Reproduction [R]

The causal_logit top-5 is {62, 6, 86, 203, 217}. This is the same set Argon reported; ranks 3 and 4 are swapped. Top-24 overlap with causal_logit: random 4, magnitude 7, activation 8, causal_action 10, taylor 10, combined 19. Magnitude and activation pick largely different units from the causal ranking.

## Does it matter after training? [P]

This was measured on validation (512 layouts) with a single seed, using the `core.yaml` recipe (H=28).

| Init | Clean success |
|---|---:|
| causal + ridge (core_s0) | 65.0% |
| random (abl_init_random) | 63.7% |

The difference is −1.4 pp [−6.2, +3.7], with 79 gains and 86 losses (p_holm=1), so the label is **Neutral**.

Prior SONAPSE-PICO P09 found causal ranking better than magnitude both before and after fine-tuning, at GRU-64. With six DAgger rounds and QAT, ASCENT finds no detectable effect of the initialisation on the final student. The prior result transfers as "a better starting point", not as "a better end point". This is single-seed, and an effect under about 5 pp cannot be excluded.
