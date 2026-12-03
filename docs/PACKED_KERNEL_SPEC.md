# Native packed streaming kernel (v0.3): `runtimes/c99/ascent_stream.{h,c}`

## Scope
* PICO v2 GRU policies with any mix of tensor codes 2, 3, 4, 8 (quantised with per-row f16 scales), 16 (f16) and 32 (f32), including quantised 1-D biases.
* PICO v1 models keep using the vendored `sonapse-pico-c99` packed kernel. That kernel already decodes i4, i8 and f16 on the fly and needs no new code.

## Execution
For every output row i:

    y_i = b_i + Σ_j (float(q_ij) · s_i) · x_j

* The q_ij codes are read straight from the packed payload:
  * `code_at()` reads at most two bytes;
  * it shifts by the bit offset, masks to b bits and sign-extends;
  * because rows are row-major over one flat code stream, INT3 and INT2 values that straddle byte boundaries are handled with no per-row alignment.
* The product `float(q) * s` is formed before the multiply-accumulate, and accumulation runs in column order. That is the same arithmetic as the FP32 expansion in `ascent_v2.c`, so on the same compiler the results are bit-identical. This was measured, not assumed: 36 weight-code × bias-code combinations, plus all ASCENT v2 models on TEST0, give |Δ| = 0 against the expanded path.
* Gate equations, order (r, z, n) and the double-precision gate arithmetic are unchanged from the vendored runtime.

## Memory
| Item | Bytes | Where |
|---|---|---|
| Packed weights | file size | heap copy (default) or caller's buffer (`ascent_stream_load_borrowed`, flash/ROM) |
| FP32 bias cache | 4·(6H + out) | heap; absent with `ASCENT_BIAS_LAZY` |
| Recurrent state h | 4H | heap |
| Gate scratch gi, gh | 2·4·3H | heap, allocated once in `agent_init` |
| Logits | 4·out | heap |
| Descriptors | `sizeof(ascent_stream_model_t)` = 304 (x86-64) | caller |

Allocation behaviour:
* No allocation happens per step.
* Nothing is expanded to FP32 except the optional bias cache.

## Interfaces
```c
pico_status_t ascent_stream_load(buf, len, verify, ASCENT_BIAS_CACHE | ASCENT_BIAS_LAZY, &model);           // copies buf
pico_status_t ascent_stream_load_borrowed(buf, len, verify, bias_mode, &model);                               // no copy
pico_status_t ascent_stream_agent_init(&agent, &model);  void ascent_stream_agent_reset(&agent);
int  ascent_stream_agent_step(&agent, obs, logits_out);   void ascent_stream_agent_free(&agent);
void ascent_stream_free(&model);
```

CLI selection (`ascent_cli info|run|bench|verify`):
* `--mode packed-stream | auto`
* `--lazy-bias`
* `--borrow`

Defaults are unchanged (`--mode legacy`). Every mode name is reported back in the `exec` field.

## Validation
* **Loading:** bounds-checked parsing with the same rejection rules as `ascent_load_v2`:
  * magic, version, kind, flags, tensor count, shapes, codes;
  * truncation, trailing bytes, checksum.
  The `selftest` command runs the malformed-file battery against both loaders.
* **UBSan:** the trap build ran 48 trace replays, the fixtures and 6 selftests with no traps.
* **ASan:** configured in CI for Linux; not yet run.

## Not done
* No fixed-point arithmetic.
* No SIMD path.
* No v1 borrowed or flash mode (the vendored kernel copies v1 tensors into heap).
* No caller-provided arena: allocation still goes through `malloc`, once at init.
