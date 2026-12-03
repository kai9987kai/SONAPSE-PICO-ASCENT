# ASCENT negative and null results

Review of earlier negatives: [docs/NEGATIVE_RESULTS_REVIEW.md](../docs/NEGATIVE_RESULTS_REVIEW.md).

1. **INT2 weights lose at every budget** (validation). At ~4.9 KB: −12.7 pp against INT4 H28. At ~1 KB: 25.0% against 36.5% for INT3. At ~500 B: 5.9% against 25.8% for INT3.
2. **Sub-1 KB students fall below the historical 4.5 KB student**: 35.1% and 25.0% against 52.1% on locked final. The byte ladder has a knee between 1 and 2.5 KB.
3. **Noise-aware training plus the filter is worse than the filter alone** (−6.0 pp, locked final). Noise-aware training also costs 4.0 pp clean.
4. **Causal-pruning initialisation had no detectable effect** after full training (−1.4 pp, n.s.). Neither did teacher-logit versus expert labels, or 8 versus 6 DAgger rounds.
5. **Removing DAgger** is −4.5 pp but inconclusive. The prior expectation was a larger effect.
6. **The filter is harmful in non-stationary worlds** (dynamic: −6.6 pp clean for core28) and under persistent **bias** corruption at ≥20%.
7. **Filters below 420 B degrade quickly.** c292 loses 21 of 174 wins at 5% noise; c164 loses more than half.
8. **The v2 file-size win does not carry over to RAM** in the current C runtime, because weights are dequantised to FP32.
9. **The upstream C runtime had a correctness bug** (f16 biases dropped in PACKED mode). It is patched here, with evidence.
