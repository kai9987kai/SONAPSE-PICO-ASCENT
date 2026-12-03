# v0.3 runtime benchmarks: parity and latency

**Status: measured on 2026-12-03.** Single laptop, x86-64 binaries run under Windows-on-ARM emulation. Treat the latencies as relative indications, not absolute performance.

## Cross-runtime PTRC parity
Produced by `python -m ascent.runtime.ptrc interop` → `evidence/metrics/runtime_interop.json` (strict build) and `runtime_interop_simd.json` (simd build).

Inputs:
* **Traces:** our NumPy reference plays TEST0 seeds 2,000,000–2,000,049 on the clean GridWorld. Upstream's two fixture traces are used exactly as shipped.
* **Runtimes compared:**
  * Python (NumPy);
  * browser JS (`web/src/core.js` under Node 24);
  * C99 in 8 modes: legacy, legacy `--packed`, expanded, packed, packed-stream, packed-stream lazy-bias, packed-stream lazy-bias borrow, auto.
* **Criteria (pass/fail):** actions must match exactly and every logit must satisfy |Δ| < 1e-5. The tolerance is not loosened anywhere.

| Case | Format | Steps | Python | JS | C99, 8 modes (strict -O2) | C99, 8 modes (simd profile) |
|---|---|---:|---|---|---|---|
| upstream `gru_quant_bias` (f16/i8/i4 biases, in_dim 7) | v1 | 240 | pass | pass | 8/8 pass | 8/8 pass |
| upstream `connectome_mixed` | v1 connectome | 250 | n/a (GRU only) | n/a | 8/8 pass | 8/8 pass |
| 6 finalists + 5 v2 students (INT2/3/4, f16/f32 biases) | v1/v2 | 27,786 | pass | pass | 8/8 pass each | 8/8 pass each |
| PICO-1 teacher (GRU-256) | v1 | 1,952 | pass | pass | **actions 1,952/1,952, max \|Δlogit\| 1.335e-05 → fails 1e-5** | 8/8 pass (3.815e-06) |

### The teacher result
* Against a float64 reference on the same observations:
  * the strict C build is off by 1.34e-05;
  * NumPy fp32 by 3.3e-06;
  * JS by 1.9e-06.
* So the C build is the less precise side. It sums the 256-wide dot products sequentially in fp32.
* Upstream's own Makefile flags (`-O3 -fassociative-math -fno-signed-zeros -fno-trapping-math`) allow vectorised partial sums. With them (our `--profile simd`), the error drops to 3.815e-06, which is exactly upstream's reported figure.
* The strict build stays the default, because v0.1/v0.2 evidence was produced with it and v0.3 changes nothing in it (actions and logits are bit-identical to the `8ea27f1` build; see `reports/REGRESSION_REPORT.md`).
* The tolerance miss is recorded, not hidden: `reports/V03_NEGATIVE_RESULTS.md`.

## 2,287-action benchmark (upstream-reported, reproduced locally)
* **Trace:** `ascent_core28_5k.pico`, TEST0 × 50. Our own trace has 2,287 steps and 31 successes.
* **Python, JS and every C mode** match all 2,287 actions.
* **C max |Δlogit|:** 2.861e-06 in the strict build (FP32 and packed). The simd build gives 2.384e-06 (FP32) and 2.861e-06 (packed), the exact values in upstream's README.
* **Status: reproduced.** Details: `evidence/external/c99_f1cea07.json`.

## Historical Python ↔ C step parity (v0.1 protocol, rerun)
* `python -m ascent.runtime.verify --out evidence/metrics/runtime_parity_v03.json` produced 148 rows (models × filters × noise × fp32/packed) and 474,398 steps.
* Actions, gates, filtered observations and traces are all equal, with max |Δlogit| 2.28e-05 under the test's 1e-3 bound. These are the same rows as v0.2.
* The v0.2 file `runtime_parity.json` is unchanged.

## Long-horizon ASCE parity (new)
* The teacher was run on big15 (90 steps) and big17 (120 steps) at 5% noise, 16 dev seeds, with these builds: `orig120` (original filter), c548, c854 and c2180.
* Python ↔ C actions, gates and observations are 100% equal in every configuration (`evidence/metrics/c99_portability_v03.json`).
* The default `orig` build stops with `E filter-budget` on both worlds. That is the reported limitation, reproduced.

## Latency (50,000 steps, filter c548 or none)
| Model | Mode | Filter | Median µs | P95 µs | P99 µs | Steps/s |
|---|---|---|---:|---:|---:|---:|
| ascent_core28_5k | legacy | none | 6.0 | 16.4 | 26.4 | 66,234 |
| ascent_core28_5k | legacy | compact | 7.7 | 21.3 | 48.0 | 52,089 |
| ascent_core28_5k | legacy --packed | none | 9.5 | 25.9 | 45.4 | 51,358 |
| ascent_core28_5k | legacy --packed | compact | 11.3 | 30.5 | 57.3 | 44,796 |
| ascent_core28_5k | packed-stream | none | 9.4 | 25.8 | 35.7 | 59,700 |
| ascent_core28_5k | packed-stream | compact | 11.2 | 30.4 | 40.0 | 48,420 |
| ascent_core28_5k | packed-stream lazy-bias | none | 9.5 | 25.9 | 39.7 | 57,445 |
| ascent_core28_5k | packed-stream lazy-bias | compact | 11.3 | 30.6 | 42.8 | 46,896 |
| ascent_core28_5k | packed-stream lazy-bias borrow | none | 9.4 | 25.8 | 37.5 | 59,775 |
| ascent_core28_5k | packed-stream lazy-bias borrow | compact | 11.3 | 30.5 | 56.0 | 45,725 |
| ascent_core28n_5k | legacy | none | 6.0 | 16.4 | 21.9 | 89,201 |
| ascent_core28n_5k | legacy | compact | 7.7 | 21.1 | 26.1 | 75,737 |
| ascent_core28n_5k | legacy --packed | none | 9.6 | 25.9 | 78.8 | 43,118 |
| ascent_core28n_5k | legacy --packed | compact | 11.2 | 30.6 | 122.0 | 35,451 |
| ascent_core28n_5k | packed-stream | none | 9.5 | 26.1 | 84.3 | 49,110 |
| ascent_core28n_5k | packed-stream | compact | 11.2 | 30.8 | 83.3 | 39,114 |
| ascent_core28n_5k | packed-stream lazy-bias | none | 9.5 | 28.4 | 89.6 | 52,654 |
| ascent_core28n_5k | packed-stream lazy-bias | compact | 11.2 | 30.7 | 81.3 | 47,695 |
| ascent_core28n_5k | packed-stream lazy-bias borrow | none | 9.5 | 29.2 | 75.9 | 54,182 |
| ascent_core28n_5k | packed-stream lazy-bias borrow | compact | 11.9 | 34.3 | 54.8 | 42,123 |
| ascent_micro14_2k5 | legacy | none | 2.7 | 7.6 | 10.3 | 198,862 |
| ascent_micro14_2k5 | legacy | compact | 4.7 | 13.6 | 17.0 | 114,428 |
| ascent_micro14_2k5 | legacy --packed | none | 4.6 | 13.8 | 42.8 | 71,414 |
| ascent_micro14_2k5 | legacy --packed | compact | 6.4 | 18.8 | 25.0 | 76,223 |
| ascent_micro14_2k5 | packed-stream | none | 4.5 | 12.4 | 17.1 | 148,375 |
| ascent_micro14_2k5 | packed-stream | compact | 6.1 | 16.7 | 23.8 | 93,666 |
| ascent_micro14_2k5 | packed-stream lazy-bias | none | 4.5 | 12.4 | 12.6 | 137,856 |
| ascent_micro14_2k5 | packed-stream lazy-bias | compact | 6.1 | 17.0 | 26.9 | 98,543 |
| ascent_micro14_2k5 | packed-stream lazy-bias borrow | none | 4.5 | 12.4 | 13.8 | 137,132 |
| ascent_micro14_2k5 | packed-stream lazy-bias borrow | compact | 6.1 | 16.8 | 17.9 | 107,713 |
| ascent_nano9_1k | legacy | none | 1.7 | 4.8 | 4.9 | 356,054 |
| ascent_nano9_1k | legacy | compact | 3.5 | 9.7 | 10.5 | 208,032 |
| ascent_nano9_1k | legacy --packed | none | 1.7 | 4.8 | 4.9 | 374,009 |
| ascent_nano9_1k | legacy --packed | compact | 3.5 | 9.8 | 10.4 | 191,003 |
| ascent_nano9_1k | packed-stream | none | 3.1 | 8.2 | 8.6 | 161,308 |
| ascent_nano9_1k | packed-stream | compact | 5.0 | 13.5 | 19.3 | 101,007 |
| ascent_nano9_1k | packed-stream lazy-bias | none | 8.2 | 8.6 | 8.8 | 152,281 |
| ascent_nano9_1k | packed-stream lazy-bias | compact | 13.0 | 13.8 | 16.3 | 89,235 |
| ascent_nano9_1k | packed-stream lazy-bias borrow | none | 3.2 | 8.6 | 8.8 | 163,339 |
| ascent_nano9_1k | packed-stream lazy-bias borrow | compact | 12.9 | 13.7 | 15.7 | 91,889 |
| ascent_pico4_512 | legacy | none | 1.0 | 2.4 | 2.4 | 629,156 |
| ascent_pico4_512 | legacy | compact | 3.0 | 7.7 | 8.7 | 176,838 |
| ascent_pico4_512 | legacy --packed | none | 0.9 | 2.4 | 2.4 | 559,995 |
| ascent_pico4_512 | legacy --packed | compact | 2.8 | 7.7 | 8.6 | 186,763 |
| ascent_pico4_512 | packed-stream | none | 1.4 | 3.8 | 3.9 | 324,478 |
| ascent_pico4_512 | packed-stream | compact | 9.2 | 10.0 | 10.9 | 131,256 |
| ascent_pico4_512 | packed-stream lazy-bias | none | 4.0 | 4.2 | 4.3 | 265,728 |
| ascent_pico4_512 | packed-stream lazy-bias | compact | 3.3 | 9.2 | 10.9 | 159,894 |
| ascent_pico4_512 | packed-stream lazy-bias borrow | none | 1.6 | 4.2 | 4.3 | 211,878 |
| ascent_pico4_512 | packed-stream lazy-bias borrow | compact | 8.6 | 9.5 | 10.3 | 132,099 |
| ascent_plus52_10k | legacy | none | 37.4 | 38.2 | 66.9 | 32,587 |
| ascent_plus52_10k | legacy | compact | 40.7 | 43.2 | 91.9 | 25,825 |
| ascent_plus52_10k | legacy --packed | none | 37.4 | 38.3 | 81.4 | 30,562 |
| ascent_plus52_10k | legacy --packed | compact | 40.1 | 42.9 | 72.5 | 30,442 |
| ascent_plus52_10k | packed-stream | none | 27.2 | 67.2 | 212.9 | 16,708 |
| ascent_plus52_10k | packed-stream | compact | 27.0 | 71.8 | 181.8 | 18,835 |
| ascent_plus52_10k | packed-stream lazy-bias | none | 41.6 | 69.4 | 203.3 | 18,260 |
| ascent_plus52_10k | packed-stream lazy-bias | compact | 37.7 | 72.8 | 195.5 | 17,963 |
| ascent_plus52_10k | packed-stream lazy-bias borrow | none | 25.2 | 70.7 | 279.2 | 17,760 |
| ascent_plus52_10k | packed-stream lazy-bias borrow | compact | 25.7 | 49.2 | 58.9 | 34,954 |
| pico1_teacher | legacy | none | 540.4 | 809.7 | 1676.8 | 1,811 |
| pico1_teacher | legacy | compact | 732.3 | 819.6 | 1532.8 | 1,486 |
| pico1_teacher | legacy --packed | none | 805.8 | 1009.3 | 1843.5 | 1,355 |
| pico1_teacher | legacy --packed | compact | 807.1 | 1030.3 | 2411.2 | 1,324 |
| pico1_teacher | packed-stream | none | 691.4 | 861.3 | 1486.0 | 1,563 |
| pico1_teacher | packed-stream | compact | 690.9 | 877.1 | 1298.7 | 1,563 |
| pico1_teacher | packed-stream lazy-bias | none | 806.2 | 891.7 | 1269.4 | 1,441 |
| pico1_teacher | packed-stream lazy-bias | compact | 807.5 | 904.5 | 1359.8 | 1,405 |
| pico1_teacher | packed-stream lazy-bias borrow | none | 626.0 | 884.4 | 1650.6 | 1,621 |
| pico1_teacher | packed-stream lazy-bias borrow | compact | 762.9 | 919.4 | 1862.3 | 1,493 |
