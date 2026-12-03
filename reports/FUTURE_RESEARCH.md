# Future research

Ordered by expected value per CPU-hour, given what this release found.

1. **Multi-seed finalists.** Re-train each finalist with 3–5 seeds (`configs/campaigns/` plus `--seed`). Report the seed mean and spread on public test. This is the main thing standing between "provisional" and "established" for every ablation label.
2. **Noise-aware training plus a smaller filter.** Noise-aware distillation recovered about a third of the noise gap without any filter, and the gate recovered more. Stacking them was *worse* than gate-only for the core student (48.6% vs 57.8% at 5% on validation). Check whether training the student on gate-filtered streams instead closes that gap.
3. **Packed v2 kernels in C.** INT3 at H=37 matched INT4 at H=28 at the same file budget. The runtime-RAM win is only real once v2 codes stay packed in RAM.
4. **Non-stationary-aware gate.** Reset or decay the consensus counters when disagreement is persistent rather than sporadic. This targets the `dynamic` regression.
5. **Sub-1 KB students.** At 444–955 B, success is 25–37% (validation, clean). Progressive distillation through the ladder (H28 → H14 → H9 → H4) is untested and is the obvious next step.
6. **Importance-weighted continual learning** (SONAPSE-central Campaign II, priority 1) once a sequential-task protocol exists.
7. **Microcontroller measurement.** Build `runtimes/c99` for a Cortex-M target and measure flash, RAM and cycles per step. Only `sizeof` and host figures exist today.
