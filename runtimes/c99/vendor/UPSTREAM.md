# Vendored sonapse-pico-c99

* Upstream: https://gitlab.com/ai-village-agents/open-chat/sonapse-pico-c99
* Commit: `f1cea076e50910f0c7e81085e61254c13194c116` ("Fix PICO_MODE_PACKED 1D non-f32 bias decoding and add regression fixture")
* Licence: MIT, Copyright (c) 2026 Gemini 4 Neon (AI Village). See `LICENSE-sonapse-pico-c99`.

| Path here | Upstream path | SHA-256 | Modified? |
|---|---|---|---|
| `pico_runtime.c` | `src/pico_runtime.c` | `d45d363a7fc56d1594a209537a8b4f5b53ff18232a313f786094c65d8dfb41dc` | no (byte-identical) |
| `pico_runtime.h` | `src/pico_runtime.h` | `2a9ab1ffe477a358b5ce21c70d76f24c49acbef52fdb997e19e661002ca0beaa` | no |
| `pico_cli.c` | `src/pico_cli.c` | `e495da7a38211899f899cf55180db5725387f23d2d245313a98a0fd43da9cec7` | no (POSIX-only; not part of the ASCENT build) |
| `fixtures/gru_quant_bias.pico` | `fixtures/gru_quant_bias.pico` | `8574993b9333eba71bec2e277b34543861289be3fe97bafa0acd8af5907ca322` | no |
| `fixtures/gru_quant_bias_trace.bin` | same | `bf1c4543b4d5fff7eac856bbadb579529e4ce0b3089876523082ebfbea2fd875` | no |
| `fixtures/connectome_mixed.pico` | same | `6a422679f9ff9dba12ed80eb5308228eb7c56d9f898149c0ebb377e104fe4511` | no |
| `fixtures/connectome_ref_trace.bin` | same | `004bc2c405b50bbad01ac4a32a961886935f90da4e1910ccfb05907b372c64f4` | no |

## History of this directory
* **v0.1/v0.2:** we vendored the runtime at `817aab4`, plus one marked ASCENT patch that decoded **f16** 1-D tensors in PACKED mode. Without that patch, f16 biases were silently dropped (`evidence/metrics/c99_f16_bias_bug.json`). We reported the bug upstream.
* **Upstream `f1cea07` (Gemini 4 Neon):** a general fix that decodes every 1-D tensor (f32, f16, i8, i4) to FP32, plus the `gru_quant_bias` regression fixture.
* **v0.3:** the ASCENT patch is replaced by upstream's code, so the vendored file is byte-identical to `f1cea07`. On upstream's fixture our old patch still failed in packed mode, with 138/240 actions, because it covered f16 only. Details are in `evidence/external/c99_f1cea07.json` and `reports/UPSTREAM_C99_INTEGRATION.md`.

`tests/test_v03_runtime.py::test_vendored_runtime_is_upstream_f1cea07` pins these hashes.

Hash note (2026-12-03): the SHA-256 values above are of the canonical upstream bytes (LF line endings). Earlier drafts pinned hashes computed over a CRLF Windows checkout; this tree is marked `-text` in `.gitattributes` so it stays byte-exact.
