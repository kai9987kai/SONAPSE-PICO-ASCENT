# Limitations

Read these before quoting any ASCENT number. The caveats in v0.1 were addressed as follows; what remains is listed honestly.

1. **Training seeds: three per finalist recipe** (v0.1 had one). The finalist recipes have 3 training seeds each; see [REPLICATES_REPORT.md](REPLICATES_REPORT.md).
   * Quote the **seed means**.
   * The seed-0 finalists were often the best seed of the three, so the v0.1 single-seed numbers overstate the sub-3 KB models.
   * Three seeds give a spread, not a precise one.
   * The pilot-ladder ablations ([DISTILLATION_REPORT.md](DISTILLATION_REPORT.md)) are still single-seed and provisional.
2. **Environment families are transfer tests only.** Families B, D, E, F and G now exist (`src/ascent/families.py`) and every finalist is evaluated on them. No model was *trained* on them.
   * Family G (continuous control) shares the observation interface, but its action semantics differ.
   * The explore family is near ceiling for the larger agents.
3. **The filter assumes a static map.** The consensus gate relies on walls staying fixed within an episode. In `dynamic` worlds it fires on most clean episodes and costs success.
4. **Corruption is synthetic and independent.** It uses simple generators (`src/ascent/corruption.py`), not recorded sensor faults.
5. **Labels come from a strong non-privileged expert.** Students imitate MapperExpert plus teacher KD. No reinforcement learning was run.
6. **Memory numbers are host numbers.** There are no microcontroller measurements. PICO v2 models are dequantised to FP32 in C. The MPMC gate exists in Python only.
7. **Selection optimism on dev and validation.** The unbiased figures are the public-test and locked-final ones, together with the replicate means.
8. **MPMC is minimal.** Only one mechanism from the brief's MPMC list (learned transition prediction plus a prediction-error gate) was built and tested; see [COGNITIVE_ARCHITECTURE_REPORT.md](COGNITIVE_ARCHITECTURE_REPORT.md). Microcircuits and local learning are still not implemented.
9. **Continual learning ran on a compatible task pair.** The default → dense protocol produced no forgetting, so it cannot rank protection methods. A task pair with real interference is still needed. See [CONTINUAL_LEARNING_REPORT.md](CONTINUAL_LEARNING_REPORT.md).
10. **Not implemented:** progressive ladder distillation, a WASM build, and packed v2 kernels in C.
11. **Historical student licence.** Argon's student states no licence. It is fetched by hash and not redistributed.
