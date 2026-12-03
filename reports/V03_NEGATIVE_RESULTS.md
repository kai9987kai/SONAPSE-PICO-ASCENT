# v0.3 negative and null results

These are reported deliberately. The v0.1 and v0.2 lists (`NEGATIVE_RESULTS.md`) still stand.

1. **ASCENT's own packed-bias patch was incomplete.** The v0.1 patch decoded only f16 1-D tensors. On upstream's `gru_quant_bias` fixture it gets **138/240** actions (max |Δ| 1.30) because it drops i8 and i4 biases. Upstream `f1cea07` gets 240/240. No shipped ASCENT model was affected, since all of them use f16 or f32 biases (`reports/UPSTREAM_C99_INTEGRATION.md`).
2. **The strict-build teacher misses the 1e-5 logit tolerance.** In the default `-O2` build without reassociation, the GRU-256 teacher's logits differ by up to **1.335e-05** from the NumPy reference. Every action (1,952/1,952) is still exact.
   * Diagnosis against float64: the strict sequential fp32 sum is the less accurate of the two.
   * The `--profile simd` build passes.
   * We did not relax the tolerance; the miss is recorded as a failure in the certificate.
3. **Packed streaming costs latency on small models.** On the desktop host, the v2 stream kernel's median step time compared with expanded FP32 was:

   | Model | Expanded FP32 | Stream kernel |
   |---|---|---|
   | Nano9 | 1.7 µs | 3.1 µs |
   | Pico4 | 1.0 µs | 1.4 µs |

   On Plus52 the stream kernel had the lower median (27.2 vs 37.4 µs) but a heavier tail (P99 213 vs 67 µs). The 81% memory saving is not free. This was measured on x86-64 under emulation on ARM64; microcontroller timing is unknown.
4. **The lazy bias brings no consistent latency benefit.** It saves 4·(6H+out) bytes, but its latency was in the noise or worse (Nano9: 8.2 vs 3.1 µs median).
5. **The Argon replication table cannot serve as replication evidence.** Its percentages match ASCENT's published figures, but the counts (n = 512), the noise label (15%) and the teacher rows match no ASCENT protocol. We recorded it verbatim and did not use it (`reports/EXTERNAL_REPLICATION_REPORT.md`).
6. **A larger torus did not help the teacher.** On big17 at 5% noise (dev split, n=256), teacher + c2180/c854/original120 scored 57.0%, against 56.6% with c548 (+25/−24, p = 1). The Core28 gain (46.1% → 52.7%, p = 0.03, uncorrected) is provisional. The policy-dependent effect is unexplained.
7. **"Aliasing on worlds ≥ 15" is too broad.** T = 16 cannot alias on big15 (side 15), because dead-reckoned offsets of seen cells span at most the world side. Only big17 and larger can alias. Odometry drift under noise is a separate effect.
8. **The upstream `pico_cli.c` does not build for macOS or native Windows.** Reported upstream, not patched (`reports/UPSTREAM_C99_INTEGRATION.md`).
