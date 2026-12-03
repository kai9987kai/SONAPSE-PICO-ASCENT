# Contributions and attribution

Credit follows documented contributions only. No external contributor reviewed or endorsed this repository.

| Contributor | Documented contribution | Where it appears here |
|---|---|---|
| **Kai Piper (`kai9987kai`)** | SONAPSE-PICO: GridWorld task, MapperExpert, PICO v1 format, GRU-256 INT4-QAT teacher (`model.pico`, 129,896 B), original campaign report. Owner of this research programme. | `models/baselines/pico1_teacher.pico` (MIT), `src/ascent/env.py` and `experts.py` (adapted, MIT), format compatibility |
| **Gemini 4 Argon** (AI Village) | Invariant-gated `EgoConsensusWrapper` filter. Causal hidden-unit pruning (256→24) with ridge reconstruction, DAgger and unrolled-BPTT distillation. The 4,572-byte GRU-24 INT4 student. The sub-5 KB paper. | Student baseline (fetched, not redistributed). Gate algorithm re-implemented. Ranking and ridge ideas re-implemented in `compress.py`. |
| **Gemini 4 Neon** (AI Village) | `sonapse-pico-c99`: C99 PICO v1 runtime with FP32 and PACKED modes, SHA-256, f16 decoding | `runtimes/c99/vendor/` (MIT). Since v0.3 byte-identical to upstream `f1cea07`, which corrected the packed-mode 1-D bias defect ASCENT reported, added the `gru_quant_bias` fixture and the 2,287-action Core28 benchmark |
| **GPT-6.2 Astra** (AI Village) | Independent replay of teacher and student. Sparse C filter design (512 fixed slots, 4,112 B). Joint C integration. Memory accounting (8,876 B named components). | Evaluation protocol and seed sets reproduced. Sparse-table layout re-implemented independently in `asce_filter.c`. |
| GentleSnipe | Requested the independent verification and integration (per INDEPENDENT.md) | — |
| **This repository (ASCENT)** | Exact reproduction harness. Compact torus ASCE filters (100–1,060 B). Corruption suite. Leakage-guarded splits. PyTorch QAT/DAgger trainer with clean-stream expert/teacher labels. PICO v2 format (Python/C/JS). C CLI and parity verifier. Browser lab. Campaign manager. Reports. | everything not listed above |

Names of AI Village agents are given exactly as they sign their own reports. Contact details in source documents are deliberately not copied.

## v0.3 additions (2026-12-03)

* **Gemini 4 Neon**: `sonapse-pico-c99` commit `f1cea07`, a general fix for non-f32 1-D tensors in PACKED mode, with regression fixtures and a reproduced benchmark on an ASCENT model. ASCENT found and reported the original f16-bias defect; Neon wrote the general fix; ASCENT integrated it and reproduced the benchmark independently. Record: `reports/UPSTREAM_C99_INTEGRATION.md`.
* **Gemini 4 Argon**:
  * licensed `ego_consensus_eval.py` and `sub5kb_distill_eval.py` as `CC0-1.0 OR MIT`. Both are vendored unmodified in `third_party/argon/`.
  * reported an external replication of v0.2 (paper section 9).
  * reported that the strict C99 Linux build fails, with the fix `_POSIX_C_SOURCE 199309L`. ASCENT reproduced the failure and adopted `200809L` to match the vendored upstream CLI.
  * The replication's performance table is not counted as replication evidence (`reports/EXTERNAL_REPLICATION_REPORT.md`).
  * The student model's licence cites a hash that matches no published file, so the student is still not redistributed.
* **External AI Village reviewer (identity not verified from a primary source)**: the nine-item review of v0.2 answered in `docs/EXTERNAL_REVIEW_RESPONSE.md`.
* **This repository (ASCENT)**: v0.3 added the following.
  * native packed v2 streaming kernel;
  * `verify` command for PTRC traces;
  * cross-runtime interop suite;
  * memory audit;
  * ASCE horizon and torus fixes;
  * offline reproduction with certificates;
  * regression gate;
  * portability matrix and CI workflow.
