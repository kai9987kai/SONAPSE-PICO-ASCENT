# Embedded deployment guide (v0.3)

**Scope of evidence.** Everything here was measured by `python -m ascent.runtime.memaudit` on a desktop host (`reports/V03_MEMORY_AUDIT.md`). **No microcontroller has been tested.** Figures are the incremental RAM of the runtime structures and do not include:
* stack;
* C runtime;
* code size;
* I/O buffers.

Leave margin for all of these.

## Pick a model and mode by RAM budget (c548 filter included)
| RAM budget | Model | Mode | Incremental RAM | Read-only image |
|---|---|---|---|---|
| 1 KB | Pico4 (444 B) | `packed-stream --lazy-bias --borrow` | 980 B | 444 B |
| 2 KB | Nano9 (955 B) | `packed-stream --lazy-bias --borrow` | 1,120 B | 955 B |
| 2 KB | Pico4 | `packed-stream` (copied image) | 1,536 B | — |
| 4 KB | Micro14 (v1) | `packed` | 3,913 B | — |
| 4 KB | Plus52 (9,774 B) | `packed-stream --lazy-bias --borrow` | 2,324 B | 9,774 B |
| 8 KB | Core28 / ASCENT-CORE28-C548 (v1) | `packed` | 7,042 B | — |
| 16 KB | Plus52 | `packed-stream` | 13,362 B | — |
| 64 KB+ | any v1 model | `legacy` (expanded FP32) | up to 31,148 B (Core28) | — |

Notes:
* **ASCENT-CORE28-C548** is a reference configuration, not a single file. It is Core28 (4,888 B package) plus the c548 filter state (548 B), 5,436 B serialised in total. **That figure is not its RAM.** The measured working set is 7,042 B.
* **v1 models** such as Core28 and Micro14 cannot yet run from a borrowed image: the vendored kernel copies tensors into the heap. Converting them to PICO v2 would allow borrowing, but **converted v2 models have not been evaluated**.

## Integration
1. Compile:
   ```
   runtimes/c99/{ascent_stream.c, ascent_v2.c, asce_filter.c, vendor/pico_runtime.c}
   ```
   Use `-std=c99`. You can drop `ascent_cli.c` and write your own loop.
2. For a flash-resident model, place the `.pico` bytes in a `const` array and call `ascent_stream_load_borrowed(buf, len, verify, ASCENT_BIAS_LAZY, &m)`.
   * `verify=1` checks the 8-byte truncated SHA-256 once at boot. It is for integrity, not authenticity.
3. Call `ascent_stream_agent_init` once; it allocates everything with `malloc`. To avoid heap use, replace these calls with a static pool: the sizes are given by `ascent_stream_agent_bytes()` and `ascent_stream_bias_cache_bytes()`.
4. Each step:
   * build the 55-float observation;
   * optionally pass it through `asce_compact_filter`;
   * call `ascent_stream_agent_step`;
   * take the argmax.
5. Before deploying, run `ascent_cli verify model.pico trace.ptrc --mode packed-stream`, on the target or under the same compiler flags. Generate the trace with `python -m ascent.runtime.ptrc gen`.

## Caveats
* **Gate arithmetic** uses `double`. On FPUs without double precision it is slower, and results may differ from the reference beyond the 1e-5 logit tolerance. This is not tested.
* **Lazy bias** saves 4·(6H+out) B but adds per-step decoding. On the x86-64 host it was not consistently faster or slower (`reports/V03_RUNTIME_BENCHMARKS.md`).
* **Long episodes:** the original ASCE filter needs `-DASCE_MAX_STEPS` for episodes over 60 steps, and that costs 8,208 B. The compact filters have no horizon limit.
