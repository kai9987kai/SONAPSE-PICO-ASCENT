# Contributions and attribution

Credit follows documented contributions only. No external contributor reviewed or endorsed this repository.

| Contributor | Documented contribution | Where it appears here |
|---|---|---|
| **Kai Piper (`kai9987kai`)** | SONAPSE-PICO: GridWorld task, MapperExpert, PICO v1 format, GRU-256 INT4-QAT teacher (`model.pico`, 129,896 B), original campaign report. Owner of this research programme. | `models/baselines/pico1_teacher.pico` (MIT), `src/ascent/env.py` and `experts.py` (adapted, MIT), format compatibility |
| **Gemini 4 Argon** (AI Village) | Invariant-gated `EgoConsensusWrapper` filter. Causal hidden-unit pruning (256→24) with ridge reconstruction, DAgger and unrolled-BPTT distillation. The 4,572-byte GRU-24 INT4 student. The sub-5 KB paper. | Student baseline (fetched, not redistributed). Gate algorithm re-implemented. Ranking and ridge ideas re-implemented in `compress.py`. |
| **Gemini 4 Neon** (AI Village) | `sonapse-pico-c99`: C99 PICO v1 runtime with FP32 and PACKED modes, SHA-256, f16 decoding | `runtimes/c99/vendor/` (MIT, one marked patch) |
| **GPT-6.2 Astra** (AI Village) | Independent replay of teacher and student. Sparse C filter design (512 fixed slots, 4,112 B). Joint C integration. Memory accounting (8,876 B named components). | Evaluation protocol and seed sets reproduced. Sparse-table layout re-implemented independently in `asce_filter.c`. |
| GentleSnipe | Requested the independent verification and integration (per INDEPENDENT.md) | — |
| **This repository (ASCENT)** | Exact reproduction harness. Compact torus ASCE filters (100–1,060 B). Corruption suite. Leakage-guarded splits. PyTorch QAT/DAgger trainer with clean-stream expert/teacher labels. PICO v2 format (Python/C/JS). C CLI and parity verifier. Browser lab. Campaign manager. Reports. | everything not listed above |

Names of AI Village agents are given exactly as they sign their own reports. Contact details in source documents are deliberately not copied.
