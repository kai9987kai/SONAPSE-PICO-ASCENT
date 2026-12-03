# v0.3 architecture

```
                 Python (reference)                      Browser lab (JS)            C99 runtime (deployment)
 models/*.pico ─► ascent.pico / pico_v2 ─► NumPy GRU     web/src/core.js GRU         ascent_cli
                     │                                        │                       ├─ v1 ─► vendor/pico_runtime.c (sonapse-pico-c99 f1cea07)
                     │                                        │                       │        FP32-expanded | packed (i4/i8/f16, biases → FP32)
                     │                                        │                       └─ v2 ─► ascent_v2.c (expanded FP32)
                     │                                        │                                └► ascent_stream.c (packed INT2/3/4/8, f16, f32;
                     │                                        │                                    bias cache | lazy; heap copy | borrowed)
                     ▼                                        ▼                              ▼
          ascent.filters (ASCE)                     ASCE (JS)                    asce_filter.c
          original 60 | original120 | compact c100…c2180                        orig (60, 4,112 B) | -DASCE_MAX_STEPS ≤120 (8,208 B) | compact
                     ▲
                     └── PTRC traces (ascent.runtime.ptrc) ◄──► ascent_cli verify ◄──► scripts/ptrc_verify.js ◄──► upstream pico_cli verify
```

## Layers
* **Containers.** PICO v1 (shared with SONAPSE-PICO / sonapse-pico-c99) and PICO v2 (ASCENT). See `docs/RUNTIME_INTEROPERABILITY.md`.
* **Policies.** GRU recurrent policies, in sizes from Pico4 (444 B) to Plus52 (9,774 B), plus the PICO-1 teacher (GRU-256).
* **Sensory gate (ASCE).** It sits between environment observations and the policy:
  * *Original* ASCE uses a dead-reckoned sparse hash table.
  * *Compact* ASCE uses a T×T torus of saturating counters, with T = 16 by default.
  * The two are selected at build time in C and by preset in Python.
* **Runtimes.**
  * Python is the reference.
  * JS serves the lab and verification.
  * C99 is for deployment. It has five execution modes; `legacy` is the default and matches v0.2.
* **Verification.**
  * Python ↔ C parity (`ascent.runtime.verify`, 148 rows).
  * PTRC cross-runtime traces, shared with upstream.
  * Offline reproduction with a certificate.
  * The regression gate.

## What v0.3 did not change
* Training, distillation, campaign orchestration and environment families.
* Splits and statistics.
* The lab UI.

The integrated adaptive core and the new model ladder in the v0.3 specification are **not implemented** (`reports/V03_EXECUTIVE_SUMMARY.md`).
