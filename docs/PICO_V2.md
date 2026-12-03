# PICO v2 (ASCENT proposal)

**Why.** In v1 the JSON header costs about 500–600 B, which is more than a 512-byte model can afford. v1 also cannot store 2- or 3-bit weights. v2 is a fixed binary layout. Readers exist in Python (`src/ascent/pico.py`), C (`runtimes/c99/ascent_v2.c`) and JS (`web/src/core.js`). All three are bounds-checked and covered by tests. PICO v1 remains fully supported and is the format for the main ASCENT-CORE comparisons.

```
offset size  field
0      4     magic "PIC2"
4      1     version = 2
5      1     kind = 0 (GRU)              anything else -> unsupported
6      2     in_dim (u16, 1..4096)
8      2     hidden (u16, 1..4096)
10     2     out_dim (u16, 1..256)
12     1     n_tensors = 6
13     1     flags = 0                   reserved; non-zero -> unsupported
14     2     reserved = 0
16     6*n   descriptors: u8 tensor_id (0..5, in order w_ih w_hh b_ih b_hh head_w head_b),
                          u8 dtype_code, u16 rows, u16 cols (must equal the GRU shapes)
...          payload, descriptor order, no padding:
               quantised (code 2,3,4,8): rows x f16 per-row scale, then ceil(rows*cols*b/8) bytes of
                                          LSB-first b-bit two's-complement codes, row-major
               f16 (16) / f32 (32): little-endian values
end-8  8     first 8 bytes of SHA-256(all preceding bytes)
```

* **Dequantisation:** `w = code * f32(f16 scale)`, with codes clamped to ±(2^(b−1)−1). The value −2^(b−1) is never written.
* **Integrity, not authenticity.** The 8-byte truncated hash detects corruption. It is not a signature. Use v1 (full SHA-256) or external signing where tampering matters.
* **Deterministic.** The same tensors and codes always give the same bytes.
* **Rejected inputs:** wrong magic, version, kind, flags, count, shape, truncated payload, trailing bytes or checksum mismatch.
* **Mixed precision** is per tensor (for example `w_ih` 3-bit, `head_w` 4-bit, biases f16).
* **v0.2 note: no packed C execution.** The v0.2 C loader dequantises v2 to FP32 at load, so v2 weight RAM is 4 B per parameter. This is still the default (`--mode legacy`).
* **v0.3: packed C execution.** `runtimes/c99/ascent_stream.c` (`--mode packed-stream`) executes v2 codes directly from the container. The bias cache is optional, and the image can be borrowed (flash-resident). Results are bit-identical to the FP32 path. See `docs/PACKED_KERNEL_SPEC.md` and `reports/V03_MEMORY_AUDIT.md`.
