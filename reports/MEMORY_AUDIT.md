# Memory audit

**Source:** `reports/memory_audit.json`, written by `python -m ascent.audit_memory`. Full table: `reports/generated/MEMORY.md`.

Model size is **not** memory. ASCENT reports separate categories:

| Category | Meaning |
|---|---|
| File B | serialized `.pico` bytes, the figure used for byte budgets |
| Tensor data / scales / container overhead | how those file bytes split |
| Packed weight RAM | weights held as INT4 in C PACKED mode (v1 only) |
| FP32 weight RAM | weights dequantised to float |
| Neural state | GRU hidden vector |
| Scratch | gate pre-activations in C |
| Filter | consensus state, from `sizeof` in C |
| Declared agent B | packed (or, if unavailable, FP32) weight RAM + state + scratch + filter |
| Exe B / peak working set | whole-process host figures, dominated by the OS and the CLI |

## Selected rows (C runtime, c548 filter)

| Model | File B | Weight RAM B | State + scratch B | Filter B | Declared agent B |
|---|---:|---:|---:|---:|---:|
| Argon student (v1) | 4,572 | 4,076 (packed) | 688 | 548 | 5,312 |
| ascent_core28_5k (v1) | 4,888 | 4,918 (packed) | 800 | 548 | 6,266 |
| ascent_micro14_2k5 (v1) | 2,480 | 2,181 (packed) | 408 | 548 | 3,137 |
| ascent_nano9_1k (v2) | 955 | 7,288 (**FP32**) | 268 | 548 | 8,104 |
| ascent_pico4_512 (v2) | 444 | 3,008 (**FP32**) | 128 | 548 | 3,684 |
| ascent_plus52_10k (v2) | 9,774 | 68,864 (**FP32**) | 1,472 | 548 | 70,884 |
| teacher (v1) | 129,896 | 132,256 (packed) | 7,184 | 548 | 139,988 |

## Findings

* With the original gate, the filter (4,112 B) was *larger than the student's weights*. c548 reduces it to 548 B.
* The smallest *declared agent* is `ascent_micro14_2k5 + c548` at 3,137 B, against 8,876 B for Argon's student with the original gate. It is also more successful: 50.5% against 41.6%/42.3% at 5% noise.
* **v2 tiny-file models are not tiny-RAM models yet.** nano9 needs more RAM than micro14. A packed INT3 kernel would bring nano9's weight RAM to about 900 B (future work).
* Peak working set (about 11 MB) is the Windows process plus the CLI. It says nothing about microcontroller fit.
