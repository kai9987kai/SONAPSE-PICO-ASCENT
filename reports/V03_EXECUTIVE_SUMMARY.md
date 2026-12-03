# SONAPSE-PICO-ASCENT v0.3: executive summary (in development, 2026-12-03)

**v0.3 is a correctness-first increment and is not frozen.**
* What is done: engineering correctness and native packed inference, which were the top two priorities of the combined v0.3 campaign.
* What is not done: the adaptive-ASCE, MPMC, continual-learning, distillation and architecture experiments. **They have not been run, and no result is claimed for them.**
* Status: v0.2 behaviour is preserved (regression gate: PASS, 0 regressions). The full suite gives **126 passed, 1 skipped**, against 43 passed and 1 skipped at baseline.

## Delivered and verified
| Area | Outcome | Evidence |
|---|---|---|
| Upstream runtime `f1cea07` | Integrated byte-identically, with provenance. ASCENT's own earlier patch was shown to be incomplete. | `reports/UPSTREAM_C99_INTEGRATION.md`, `evidence/external/c99_f1cea07.json` |
| Bias representation regression suite | v1 {f32, f16, i8, i4} × odd dimensions; v2 6 weight codes × 6 bias codes; 5,000-step horizon | `tests/test_v03_runtime.py` (75 tests) |
| 2,287-action benchmark | Reproduced locally in Python, JS and 8 C modes. With `--profile simd`, upstream's figures are matched exactly. | `evidence/metrics/runtime_interop*.json` |
| Cross-runtime PTRC interop | 15 cases. All pass except the teacher under the strict build (logit 1.34e-05, actions exact). | `docs/RUNTIME_INTEROPERABILITY.md` |
| Native packed v2 kernel | INT2/3/4/8/f16/f32 weights; bias cache or lazy bias; borrowed image. Bit-identical to FP32. | `docs/PACKED_KERNEL_SPEC.md` |
| Memory audit and embedded budgets | 7 modes × 2 filters × 7 models, sorted into 1–64 KB fit classes. Plus52 uses 81% less RAM. | `reports/V03_MEMORY_AUDIT.md`, `docs/EMBEDDED_DEPLOYMENT.md` |
| External review issues 1–6 | All reproduced and fixed or answered. | `docs/EXTERNAL_REVIEW_RESPONSE.md` |
| C99 portability | 200809L chosen over 199309L; 60/60 builds across 6 targets; UBSan clean. CI workflow added but **not run**. | `evidence/metrics/c99_portability_v03.json` |
| Build tags | `orig`, `orig120`, `c854`, `c2180`, plus diagnostics | `test_build_tags_and_diagnostics` |
| ASCE horizon and aliasing | Opt-in 120-step original filter; larger torus presets; Python ↔ C parity on big15/big17 | `eval_v03_asce_big17.json` (exploratory) |
| Offline reproduction | Local → cache → URL resolution with a SHA check at each step; certificate; tests for corrupt and missing artifacts | `tests/test_v03_reproduce.py`, `evidence/certificates/REPRODUCIBILITY_v03.json` |
| Argon external replication | Recorded with 8 discrepancies; scripts vendored under their licence; student **not** vendored because of a hash mismatch | `reports/EXTERNAL_REPLICATION_REPORT.md` |
| ASCENT-CORE28-C548 reference | 4,888 + 548 = 5,436 B serialised. Measured RAM is 7,042 B; the serialised figure is **not** total RAM. | `docs/EMBEDDED_DEPLOYMENT.md` |
| Regression gate | `python -m ascent.regression snapshot/compare` | `reports/REGRESSION_REPORT.md` |

## Not done (remaining work, in priority order)
1. **Run CI on real Linux and macOS**, including ASan. This needs a push, which requires the owner's authorisation.
2. **Adaptive ASCE.**
   * Adaptive disagreement decay.
   * Confirm c2180 vs c548 on a frozen split. Planned design: paired seeds, Holm correction, 3 noise levels × 3 world sizes.
3. **Noise × gate factorial experiment** (review item 7). Planned design: {clean-trained, noise-trained} × {no gate, c548, c2180} × {0, 5, 10% noise}, with 3 training seeds.
4. **Visibility-aware MPMC** (review item 8). The idea is to suppress erasure only for cells that were never observed.
5. **Continual learning with real interference** (review item 9). Planned task sequences: default → dynamic → sparse_res → keydoor.
6. **Rank-k Procrustes alignment** for distillation.
7. **New model ladder and integrated adaptive core.**
8. **Research-bank integration and web lab extensions.** These include a packed-mode toggle and a memory panel.
9. **v0.3 splits and freeze** (`evidence/manifests/V03_FREEZE.json`) and `v03-*` campaign profiles. No locked v0.3 seeds have been created or exposed.
10. **v1 borrowed or flash execution.**
11. **Remote publication:** git push and Hugging Face. This waits for the owner's authorisation and a frozen release.

## Spec documents not produced (no data to report)
These reports would describe experiments that have not been run, so writing them would invent content:
* `V03_SCIENTIFIC_REPORT`
* `V03_ADAPTIVE_ASCE_REPORT`
* `V03_MPMC_REPORT`
* `V03_CONTINUAL_LEARNING_REPORT`
* `V03_DISTILLATION_REPORT`
* `V03_REPLICATION_REPORT`
* `V03_FREEZE.json`

The runtime replication work is in `UPSTREAM_C99_INTEGRATION.md` and `EXTERNAL_REPLICATION_REPORT.md`.

## Result labels
| Label | Results |
|---|---|
| **Reproduced** | 13/13 historical counts; 18,101 vectors; 2,287-action trace; external review issues 1–6 |
| **New** | Stream kernel memory and latency; interop; portability |
| **Exploratory / provisional** | big17 c2180 result |
| **Historical** | All v0.1 and v0.2 reports, unchanged |
| **Hypothesis** | Every item in "Not done" |
