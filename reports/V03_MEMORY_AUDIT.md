# v0.3 memory audit: packed streaming inference

**Status: measured on 2026-12-03.** All numbers come from `python -m ascent.runtime.memaudit` → `evidence/metrics/runtime_memory_v03.json`. The setup:
* executable `ascent_cli_c548.exe`, 255,488 B;
* zig cc 0.17.1, strict profile `-std=c99 -O2`;
* host: Windows 11 on ARM64; the executable is x86-64, running under emulation;
* 50,000 timed steps per row.

The v0.2 audit (`reports/MEMORY_AUDIT.md`) is kept unchanged.

## Accounting boundary (identical for every mode)
* **Incremental RAM** is the sum of:
  * the weight heap: expanded FP32 arrays, the vendored packed tensors with their FP32 row scales, or the stream kernel's retained file copy plus its FP32 bias cache;
  * the recurrent state, gate scratch and logits;
  * the model and tensor descriptor structs;
  * the c548 filter state (548 B).
* It excludes the C runtime, the stack, the executable image and the process baseline. Process-wide peak working set is recorded in the JSON (≈11 MB, dominated by the CRT) only for context.
* **Flash** means bytes executed in place from a borrowed, read-only image (`--borrow`). It is reported separately and never counted as RAM.
* **Stack is not measured.** No portable probe was available. The step functions use no VLAs and no recursion, and their largest locals are the 256-float logits buffer in the CLI and a 64-byte INT4 unpack buffer in the vendored kernel.

## What the external memory figures measured
The external review reported Plus52 at 68,864 B and Pico4 at 3,008 B of "runtime memory". Both are exactly `parameters × 4`: the **expanded FP32 weight arrays only** (`weight_ram_bytes` from `ascent_cli info` in the default mode). They exclude agent state, descriptors and filter. That boundary is verified and the figures reproduce exactly: `tests/test_v03_runtime.py::test_stream_memory_accounting`.

## Results (c548 filter included)
| Model | File B | Mode → exec path | Weight heap | Flash | Bias cache | Agent | Descr. | c548 | **Incremental RAM** | vs legacy |
|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ascent_core28_5k | 4,888 | legacy → `v1-expanded-fp32` | 29,024 | 0 | 0 | 800 | 776 | 548 | **31,148** | — |
| ascent_core28_5k | 4,888 | legacy --packed → `v1-packed` | 4,918 | 0 | 0 | 800 | 776 | 548 | **7,042** | -77% |
| ascent_core28_5k | 4,888 | packed-stream → `v1-packed` | 4,918 | 0 | 0 | 800 | 776 | 548 | **7,042** | -77% |
| ascent_core28_5k | 4,888 | packed-stream lazy-bias → `v1-packed` | 4,918 | 0 | 0 | 800 | 776 | 548 | **7,042** | -77% |
| ascent_core28_5k | 4,888 | packed-stream lazy-bias borrow → `v1-packed` | 4,918 | 0 | 0 | 800 | 776 | 548 | **7,042** | -77% |
| ascent_core28n_5k | 4,888 | legacy → `v1-expanded-fp32` | 29,024 | 0 | 0 | 800 | 776 | 548 | **31,148** | — |
| ascent_core28n_5k | 4,888 | legacy --packed → `v1-packed` | 4,918 | 0 | 0 | 800 | 776 | 548 | **7,042** | -77% |
| ascent_core28n_5k | 4,888 | packed-stream → `v1-packed` | 4,918 | 0 | 0 | 800 | 776 | 548 | **7,042** | -77% |
| ascent_core28n_5k | 4,888 | packed-stream lazy-bias → `v1-packed` | 4,918 | 0 | 0 | 800 | 776 | 548 | **7,042** | -77% |
| ascent_core28n_5k | 4,888 | packed-stream lazy-bias borrow → `v1-packed` | 4,918 | 0 | 0 | 800 | 776 | 548 | **7,042** | -77% |
| ascent_micro14_2k5 | 2,480 | legacy → `v1-expanded-fp32` | 12,168 | 0 | 0 | 408 | 776 | 548 | **13,900** | — |
| ascent_micro14_2k5 | 2,480 | legacy --packed → `v1-packed` | 2,181 | 0 | 0 | 408 | 776 | 548 | **3,913** | -72% |
| ascent_micro14_2k5 | 2,480 | packed-stream → `v1-packed` | 2,181 | 0 | 0 | 408 | 776 | 548 | **3,913** | -72% |
| ascent_micro14_2k5 | 2,480 | packed-stream lazy-bias → `v1-packed` | 2,181 | 0 | 0 | 408 | 776 | 548 | **3,913** | -72% |
| ascent_micro14_2k5 | 2,480 | packed-stream lazy-bias borrow → `v1-packed` | 2,181 | 0 | 0 | 408 | 776 | 548 | **3,913** | -72% |
| ascent_nano9_1k | 955 | legacy → `v2-expanded-fp32` | 7,288 | 0 | 0 | 268 | 776 | 548 | **8,880** | — |
| ascent_nano9_1k | 955 | legacy --packed → `v2-expanded-fp32` | 7,288 | 0 | 0 | 268 | 776 | 548 | **8,880** | +0% |
| ascent_nano9_1k | 955 | packed-stream → `v2-packed-stream` | 1,187 | 0 | 232 | 268 | 304 | 548 | **2,307** | -74% |
| ascent_nano9_1k | 955 | packed-stream lazy-bias → `v2-packed-stream-lazy-bias` | 955 | 0 | 0 | 268 | 304 | 548 | **2,075** | -77% |
| ascent_nano9_1k | 955 | packed-stream lazy-bias borrow → `v2-packed-stream-lazy-bias-borrowed` | 0 | 955 | 0 | 268 | 304 | 548 | **1,120** | -87% |
| ascent_pico4_512 | 444 | legacy → `v2-expanded-fp32` | 3,008 | 0 | 0 | 128 | 776 | 548 | **4,460** | — |
| ascent_pico4_512 | 444 | legacy --packed → `v2-expanded-fp32` | 3,008 | 0 | 0 | 128 | 776 | 548 | **4,460** | +0% |
| ascent_pico4_512 | 444 | packed-stream → `v2-packed-stream` | 556 | 0 | 112 | 128 | 304 | 548 | **1,536** | -66% |
| ascent_pico4_512 | 444 | packed-stream lazy-bias → `v2-packed-stream-lazy-bias` | 444 | 0 | 0 | 128 | 304 | 548 | **1,424** | -68% |
| ascent_pico4_512 | 444 | packed-stream lazy-bias borrow → `v2-packed-stream-lazy-bias-borrowed` | 0 | 444 | 0 | 128 | 304 | 548 | **980** | -78% |
| ascent_plus52_10k | 9,774 | legacy → `v2-expanded-fp32` | 68,864 | 0 | 0 | 1,472 | 776 | 548 | **71,660** | — |
| ascent_plus52_10k | 9,774 | legacy --packed → `v2-expanded-fp32` | 68,864 | 0 | 0 | 1,472 | 776 | 548 | **71,660** | +0% |
| ascent_plus52_10k | 9,774 | packed-stream → `v2-packed-stream` | 11,038 | 0 | 1,264 | 1,472 | 304 | 548 | **13,362** | -81% |
| ascent_plus52_10k | 9,774 | packed-stream lazy-bias → `v2-packed-stream-lazy-bias` | 9,774 | 0 | 0 | 1,472 | 304 | 548 | **12,098** | -83% |
| ascent_plus52_10k | 9,774 | packed-stream lazy-bias borrow → `v2-packed-stream-lazy-bias-borrowed` | 0 | 9,774 | 0 | 1,472 | 304 | 548 | **2,324** | -97% |
| pico1_teacher | 129,896 | legacy → `v1-expanded-fp32` | 965,648 | 0 | 0 | 7,184 | 776 | 548 | **974,156** | — |
| pico1_teacher | 129,896 | legacy --packed → `v1-packed` | 132,256 | 0 | 0 | 7,184 | 776 | 548 | **140,764** | -86% |
| pico1_teacher | 129,896 | packed-stream → `v1-packed` | 132,256 | 0 | 0 | 7,184 | 776 | 548 | **140,764** | -86% |
| pico1_teacher | 129,896 | packed-stream lazy-bias → `v1-packed` | 132,256 | 0 | 0 | 7,184 | 776 | 548 | **140,764** | -86% |
| pico1_teacher | 129,896 | packed-stream lazy-bias borrow → `v1-packed` | 132,256 | 0 | 0 | 7,184 | 776 | 548 | **140,764** | -86% |

### Reading the table
* **v2 models (Pico4, Nano9, Plus52).** Before v0.3 the C runtime always expanded v2 to FP32, and `--packed` did not help because no packed v2 kernel existed. The new `packed-stream` mode keeps 2/3/4-bit codes packed:
  * Plus52: 71,660 B → 13,362 B (**−81%**).
  * Nano9: −74%.
  * Pico4: −66%.
  * Lazy bias decoding removes the FP32 bias cache, saving 112–1,264 B.
  * With a borrowed, flash-resident image: Plus52 needs **2,324 B of RAM** and 9,774 B of flash; Pico4 980 B and Nano9 1,120 B.
* **v1 models (Core28, Micro14).** The vendored packed kernel (`--packed`, since v0.1) already avoided expansion, at −77% and −72%. `packed-stream` maps to that same kernel for v1, so v0.3 adds nothing for v1. Lazy bias and borrowed images are v2-only.
* **Teacher.** Packed reduces 974,156 B to 140,764 B (−86%), through the v1 vendored kernel.
* **The 50% target** (≥50% reduction of comparable working memory) is met by every v2 finalist. The **75% stretch target** is met by Plus52, by Nano9 in borrowed mode, and by Pico4 in borrowed mode. Without borrowing, Pico4 reaches −66% and Nano9 −74%.

## ASCENT-CORE28-C548 reference system
* The serialised bytes total 5,436 B: 4,888 B of model package plus 548 B of filter state.
* The measured incremental inference RAM is **7,042 B**:
  * 4,918 B of packed weights with FP32 row scales;
  * 800 B of agent state and scratch;
  * 776 B of descriptors;
  * 548 B of filter.
* The configuration therefore does **not** run in 5,436 B of RAM. The descriptor structs (776 B) and the FP32 row scales are the largest avoidable overheads.
* A v1 borrowed or flash-resident path, analogous to the v2 one, would bring RAM to about 2,124 B (agent + descriptors + filter). It is **not implemented**; see `reports/V03_LIMITATIONS.md`.

## Embedded budget fit (simulated; no microcontroller was tested)
This is the inference working set only. It excludes CRT, stack and firmware image. Flash is listed separately.

| Model | Mode | Incremental RAM (with c548) | Flash-resident weights | 1 KB | 2 KB | 4 KB | 8 KB | 16 KB | 32 KB | 64 KB |
|---|---|---:|---:|:-:|:-:|:-:|:-:|:-:|:-:|:-:|
| ascent_core28_5k | legacy | 31,148 | 0 | — | — | — | — | — | fits | fits |
| ascent_core28_5k | legacy --packed | 7,042 | 0 | — | — | — | fits | fits | fits | fits |
| ascent_core28_5k | packed-stream | 7,042 | 0 | — | — | — | fits | fits | fits | fits |
| ascent_core28_5k | packed-stream lazy-bias borrow | 7,042 | 0 | — | — | — | fits | fits | fits | fits |
| ascent_core28n_5k | legacy | 31,148 | 0 | — | — | — | — | — | fits | fits |
| ascent_core28n_5k | legacy --packed | 7,042 | 0 | — | — | — | fits | fits | fits | fits |
| ascent_core28n_5k | packed-stream | 7,042 | 0 | — | — | — | fits | fits | fits | fits |
| ascent_core28n_5k | packed-stream lazy-bias borrow | 7,042 | 0 | — | — | — | fits | fits | fits | fits |
| ascent_micro14_2k5 | legacy | 13,900 | 0 | — | — | — | — | fits | fits | fits |
| ascent_micro14_2k5 | legacy --packed | 3,913 | 0 | — | — | fits | fits | fits | fits | fits |
| ascent_micro14_2k5 | packed-stream | 3,913 | 0 | — | — | fits | fits | fits | fits | fits |
| ascent_micro14_2k5 | packed-stream lazy-bias borrow | 3,913 | 0 | — | — | fits | fits | fits | fits | fits |
| ascent_nano9_1k | legacy | 8,880 | 0 | — | — | — | — | fits | fits | fits |
| ascent_nano9_1k | legacy --packed | 8,880 | 0 | — | — | — | — | fits | fits | fits |
| ascent_nano9_1k | packed-stream | 2,307 | 0 | — | — | fits | fits | fits | fits | fits |
| ascent_nano9_1k | packed-stream lazy-bias borrow | 1,120 | 955 | — | fits | fits | fits | fits | fits | fits |
| ascent_pico4_512 | legacy | 4,460 | 0 | — | — | — | fits | fits | fits | fits |
| ascent_pico4_512 | legacy --packed | 4,460 | 0 | — | — | — | fits | fits | fits | fits |
| ascent_pico4_512 | packed-stream | 1,536 | 0 | — | fits | fits | fits | fits | fits | fits |
| ascent_pico4_512 | packed-stream lazy-bias borrow | 980 | 444 | fits | fits | fits | fits | fits | fits | fits |
| ascent_plus52_10k | legacy | 71,660 | 0 | — | — | — | — | — | — | — |
| ascent_plus52_10k | legacy --packed | 71,660 | 0 | — | — | — | — | — | — | — |
| ascent_plus52_10k | packed-stream | 13,362 | 0 | — | — | — | — | fits | fits | fits |
| ascent_plus52_10k | packed-stream lazy-bias borrow | 2,324 | 9,774 | — | — | fits | fits | fits | fits | fits |
| pico1_teacher | legacy | 974,156 | 0 | — | — | — | — | — | — | — |
| pico1_teacher | legacy --packed | 140,764 | 0 | — | — | — | — | — | — | — |
| pico1_teacher | packed-stream | 140,764 | 0 | — | — | — | — | — | — | — |
| pico1_teacher | packed-stream lazy-bias borrow | 140,764 | 0 | — | — | — | — | — | — | — |

## Latency
See `reports/V03_RUNTIME_BENCHMARKS.md`. In short:
* The stream kernel is not slower at the median for Plus52: 27 µs vs 40.7 µs expanded.
* Its tail latencies on this emulated host are noisy: P99 reaches 58–196 µs depending on mode.
* Lazy bias decoding raised the Nano9 median from 5.0 µs to 13.0 µs in this run but lowered Pico4's.
* Single-run timings on an emulated x86 binary are not a reliable basis for latency claims below about 2×.
