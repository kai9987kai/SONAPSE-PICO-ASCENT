# Limitations

Read these before quoting any ASCENT number.

1. **One training seed per configuration.** Every pilot student comes from a single training seed. Confidence intervals cover evaluation-layout sampling only, not training variance. Ablation labels such as "Supported" mean an effect on *this* trained model. They are not established as a property of the method. The spec asked for multi-seed finalists. That was not done because of CPU time (the pilot took several hours on a laptop CPU).
2. **One environment family.** Everything runs in the original 13×13 GridWorld or the in-family variants (big15, big17, dense, sparse_res, dynamic). The Family D–G environments in the brief were not implemented. Cross-environment claims are limited to in-family variants.
3. **The filter assumes a static map.** The consensus gate (original and compact) relies on the wall layout being invariant within an episode. On the `dynamic` variant it fires on most *clean* episodes and can cost success (original student 133 → 118 clean).
4. **Corruption is synthetic and independent.** Flip, burst, sticky, dropout, feature-drop, stale and bias are simple generators (`src/ascent/corruption.py`). They are not recorded sensor faults.
5. **Labels come from a strong non-privileged expert.** Students imitate MapperExpert (94% clean) plus teacher KD. A student's ceiling is limited by that expert. No reinforcement learning was run.
6. **Memory numbers are host numbers.** C sizes come from `sizeof` and the zig-cc build on Windows ARM64. Peak working set is a whole-process figure dominated by the OS. No microcontroller was built or measured. PICO v2 models are dequantised to FP32 in C (4 B per parameter of RAM). See `MEMORY_AUDIT.md`.
7. **Selection optimism on dev.** Each student's checkpoint was chosen by its best dev round (256 layouts). Finalists were chosen on validation (512). Public-test and locked-final numbers are the unbiased ones.
8. **Not implemented.** MPMC predictive memory, connectome microcircuits, local learning, continual learning, a learned filter, a progressive ladder (students were each distilled from the teacher, not from the next size up) and a WASM build. See `COGNITIVE_ARCHITECTURE_REPORT.md` and `CONTINUAL_LEARNING_REPORT.md`.
9. **Historical student licence.** Argon's 4,572 B student states no licence. ASCENT downloads it by hash for comparison but does not redistribute it. The gate was re-implemented from its description and verified for parity, not copied.
