# C99 runtime parity

**Status: verified for every model in `evidence/metrics/runtime_parity.json`.** The full table is in `reports/generated/RUNTIME_PARITY.md`. To regenerate it, run `python -m ascent.runtime.verify`.

## Method

`runtimes/c99/build/ascent_cli_<tag>.exe run` is driven step by step over a pipe (`src/ascent/runtime/verify.py`). On each step, Python and C each receive:

* the same raw observation stream;
* the same corruption RNG draws.

They each run the filter and the GRU. The check compares filtered observations, gate decisions, actions, logits and hidden state at every step. Each condition covers 48 dev episodes, with the C runtime in both FP32 and PACKED (INT4-in-RAM) mode, at clean and at 5% noise.

## Result

For every model × filter (none, original, c548, c292, c100) × noise × mode cell, actions, gates, filtered observations and whole traces were all 100% equal. Logits agreed to within 2.3e-5 and hidden states to within 3e-6. The differences come from float summation order.

## A bug found in the upstream C runtime

`sonapse-pico-c99` (MIT, vendored in `runtimes/c99/vendor/`) silently drops f16 bias tensors in PACKED mode. Evidence is in `evidence/metrics/c99_f16_bias_bug.json`.

| Build | Actions equal | Traces equal | Max logit diff |
|---|---:|---:|---:|
| Unpatched, PACKED | 580/752 | 0/16 | 5.58 |
| Unpatched, FP32 | 752/752 | 16/16 | 2.9e-6 |
| ASCENT patch, PACKED | 752/752 | 16/16 | < 2.3e-5 |

The bug only shows up with f16 biases. The released teacher and student use f32 biases, so their historical results are unaffected. The patch is marked `ASCENT PATCH` in `decode_tensor` and decodes a single-row f16 tensor to f32. It should be offered upstream.

## Sanitisers and malformed input

* `ascent_cli selftest` rejects truncated, bit-flipped, wrong-magic and oversized-shape files.
* A UBSan build of the CLI ran clean.
* CI (`.github/workflows/ci.yml`) adds an ASan + UBSan job on Linux.

## Not verified

* PICO v2 models run in C at FP32 only: they are dequantised at load and there is no packed v2 kernel.
* Microcontroller targets were not built or run. All C numbers come from a Windows ARM64 host (zig cc).
