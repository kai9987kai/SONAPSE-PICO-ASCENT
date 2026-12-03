# Continual learning

**Code:** `train.py` (`init_from`, `variant`, `ewc_lambda`, `replay_frac`). **Campaign:** `configs/campaigns/extensions.yaml`. **Evidence:** `evidence/metrics/eval_continual_public_test_{default,dense}.parquet` and `extensions_summary.json`.

## Protocol

1. **Task A** (old) is the default world. **Task B** (new) is `dense` (wall probability 0.28). The start model is the frozen `ascent_core28_5k`.
2. Fine-tune on task B with DAgger: 4 rounds × 512 episodes, 6 epochs, QAT throughout.
3. Three arms, each run with 3 fine-tuning seeds:
   * **naive:** fine-tune on task B only;
   * **EWC:** diagonal-Fisher penalty, λ = 2,000, with the Fisher estimated on 256 task-A episodes. This is SONAPSE-central's best-supported protection mechanism.
   * **replay:** 25% of each round's episodes come from task A.
4. Checkpoint selection uses the mean of the task-A and task-B dev scores for every arm.
5. Evaluation: public test, 2,048 layouts per world.

## Results [N]

The start model scores 69.0% on default and 49.0% on dense.

| Arm | Default (old task), mean ± sd | Dense (new task), mean ± sd |
|---|---|---|
| naive | 70.7 ± 1.3 | 52.4 ± 0.9 |
| EWC | 69.0 ± 0.9 | 49.5 ± 0.8 |
| replay | 70.5 ± 1.3 | 51.1 ± 1.1 |

Per-seed paired tests are in `reports/generated/EXTENSIONS.md`.

* **No catastrophic forgetting occurred.** Naive fine-tuning on dense maps *did not* hurt the default world. It changed by +0.2 to +2.6 pp, and none of those changes is significant after Holm correction. It improved dense by +2.4 to +4.2 pp (significant for 2 of 3 seeds).
* **EWC only cost plasticity.** It reduced the new-task gain on every seed (−2.0 to −4.5 pp; significant for seed 2) and protected nothing, because nothing was being lost.
* **Replay was neutral to slightly negative.**

## Interpretation and remaining gap

Default → dense is a *compatible* task pair: denser walls need the same skills. It therefore cannot show the benefit of a protection method. The other families were considered as task B and rejected for this round:

* narrow view and continuous control have poor label sources (the expert scores 11% and 82%, and its dead reckoning is invalid in G);
* survival and explore are near-compatible with the default world.

**Still open:** a task pair with real interference, for example reversed action mapping or a conflicting reward rule, so that EWC, replay and importance protection can be compared where forgetting actually happens.
