# Runtime interoperability: ASCENT ⇄ sonapse-pico-c99

This document is the contract that lets SONAPSE-PICO-ASCENT and `sonapse-pico-c99` exchange models, fixtures and traces. Both projects may cite and reuse it under MIT.

## 1. Containers
| Container | Magic | Defined by | Readers |
|---|---|---|---|
| PICO v1 | `PICO`, version 1 | SONAPSE-PICO | ASCENT Python (`src/ascent/pico.py`), ASCENT JS (`web/src/core.js`), sonapse-pico-c99 (all), ASCENT C via the vendored runtime |
| PICO v2 | `PIC2`, version 2 | ASCENT (`docs/PICO_V2.md`) | ASCENT Python, JS, C (`ascent_v2.c` expanded; `ascent_stream.c` packed). **sonapse-pico-c99 does not read v2.** |

PICO v1 layout:
* a 12-byte header: magic, u16 version, u16 flags, u32 header length;
* a JSON header;
* the payload, which starts at the next 8-byte boundary;
* a full 32-byte SHA-256 trailer over all preceding bytes.

v2 is fixed-binary and ends with an 8-byte truncated SHA-256. That trailer is integrity, not authenticity.

## 2. Tensor representations
| Representation | v1 dtype | v2 code | Encoding | Scale |
|---|---|---|---|---|
| FP32 | `f32` | 32 | little-endian IEEE-754 binary32 | — |
| FP16 | `f16` | 16 | little-endian binary16 | — |
| INT8 | `i8` | 8 | two's-complement bytes | per-row f16 |
| INT4 | `i4` | 4 | v1: two signed nibbles per byte, **low nibble first**, row-major over the flattened tensor (rows need not start on a byte boundary when cols is odd); v2: LSB-first 4-bit codes | per-row f16 |
| INT3 / INT2 | — | 3 / 2 | LSB-first b-bit two's-complement codes, row-major, packed across byte boundaries (non-byte-aligned) | per-row f16 |

Notes:
* 1-D vectors (biases, `head_b`) are stored as shape `[1, n]`, so a quantised bias has a single row scale.
* Dequantisation is `w = float(code) * float(f16 scale)`, computed in binary32.
* Codes are written clamped to ±(2^(b−1)−1).
* Readers sign-extend the full b-bit range.

## 3. Bias decoding (normative since upstream `f1cea07`)
* Every runtime must apply 1-D tensors of **any** representation. A runtime that drops a non-f32 bias is non-conforming. That is the defect fixed in `f1cea07`.
* Reference behaviour: decode biases to FP32 once at load (vendored runtime in both modes; ASCENT stream kernel by default).
* Optional behaviour: decode on demand per step (ASCENT `--lazy-bias`, v2 only). It must give results bit-identical to the cached path, and it is tested to.

## 4. GRU semantics (both projects)
PyTorch gate order (r, z, n):

```
gi = W_ih x + b_ih ; gh = W_hh h + b_hh                     (binary32 dot products, then + bias)
r = σ(gi_r + gh_r) ; z = σ(gi_z + gh_z) ; n = tanh(gi_n + r·gh_n)   (C: computed in double, stored as float)
h' = (1 − z)·n + z·h ; logits = head_w h' + head_b ; action = argmax, first index on ties
```

## 5. PTRC trace format (cross-runtime vectors)
```
header   "<4sIII"   b"PTRC", n_episodes, in_dim, out_dim
episode  "<III"     seed, n_steps, success
step     f32[in_dim] observation · f32[out_dim] reference logits · u32 reference action
```
Here is how each project produces and checks traces:
* **Writers:** upstream `scripts/gen_traces.py`, which uses the SONAPSE-PICO runtime, and ASCENT `python -m ascent.runtime.ptrc gen`, which uses the ASCENT NumPy reference.
* **Verifiers:**
  * upstream `pico_cli verify` (POSIX);
  * ASCENT `ascent_cli verify` (all platforms, every execution mode);
  * `python -m ascent.runtime.ptrc verify --runtime py|js|c`.
* **Verification semantics:** reset the state at each episode, feed each recorded observation, require the same action, and require |Δlogit| < tol for every logit.

## 6. Tolerances
| Quantity | Requirement |
|---|---|
| action | exact |
| logits | abs < 1e-5 (default, both projects) |
| ASCE gate decision, filtered observation bits | exact (ASCENT `runtime.verify`) |
| hidden state | abs < 1e-4 (ASCENT `runtime.verify`) |

Known limitation:
* For GRU-256 (the PICO-1 teacher), a strictly sequential fp32 C build (`-O2`, no reassociation) differs by up to 1.34e-05 from a float64 reference, so it fails the 1e-5 logit tolerance with every action still exact.
* Builds that allow vectorised reduction (upstream's Makefile; ASCENT `--profile simd`) pass.
* The tolerance is not relaxed. See `reports/V03_RUNTIME_BENCHMARKS.md`.

## 7. Shared fixtures
| Fixture | Origin | Licence | Covers |
|---|---|---|---|
| `runtimes/c99/vendor/fixtures/gru_quant_bias.pico` + trace | sonapse-pico-c99 `f1cea07` | MIT | f16/i8/i4 biases, mixed weights, odd in_dim |
| `runtimes/c99/vendor/fixtures/connectome_mixed.pico` + trace | sonapse-pico-c99 | MIT | connectome kind (C only) |
| `evidence/traces/*_test0_50.ptrc` | ASCENT v0.3 | MIT | 13 ASCENT/teacher models, TEST0 × 50 |
| generated in `tests/test_v03_runtime.py` | ASCENT v0.3 | MIT | every v1 bias dtype × odd dims; every v2 weight code × every bias code; 5,000-step horizon |

Hashes of the vendored fixtures are pinned in `tests/test_v03_runtime.py`.

## 8. Supported architectures
| | ASCENT Python | ASCENT JS | ASCENT C (vendored + v2 loader + stream) | sonapse-pico-c99 |
|---|---|---|---|---|
| GRU, v1 | yes | yes (4 outputs) | yes | yes |
| GRU, v2 | yes | yes (4 outputs) | yes (expanded and packed-stream) | no |
| Connectome, v1 | no | no | yes (vendored) | yes |

## 9. Limitations
* The JS lab GRU is fixed at 4 outputs.
* The v2 stream kernel is GRU-only.
* Upstream `pico_cli.c` is POSIX-only and does not compile for macOS as is (`reports/UPSTREAM_C99_INTEGRATION.md`).
* Platform coverage:
  * executed: Windows x86-64 (emulated on ARM64);
  * cross-compiled and linked, **not executed**: Linux glibc/musl (x86-64, aarch64), macOS aarch64, Windows GNU;
  * CI: `.github/workflows/c99-portability.yml`, added and not yet run.
