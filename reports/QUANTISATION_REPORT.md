# Quantisation and the PICO v2 container

## Container overhead

A PICO v1 JSON header costs 650–790 B per file:

| Model | Overhead | Share of file |
|---|---:|---:|
| Argon student | 792 B | 17% |
| ascent_core28_5k | 658 B | 13% |

PICO v2 ([docs/PICO_V2.md](../docs/PICO_V2.md)) costs a fixed 60 B for a GRU: 16 B header, 36 B descriptors, 8 B check. That saving is what makes the 444 B and 955 B models possible at all.

## Bit width at a fixed ~4.9 KB budget [P] (validation, n=512, single seed)

| Config | Hidden | Clean | vs v1 INT4 H28 |
|---|---:|---:|---|
| v1 INT4 | 28 | 66.2% | reference |
| v2 INT3 | 37 | 66.2% | +0.0 pp, Neutral |
| v2 INT2 | 48 | 53.5% | −12.7 pp, Harmful (p_holm 1.3e-5) |

At ~1 KB, INT3 H9 (36.5%) beats INT2 H12 (25.0%). At ~500 B, INT3 H4 (25.8%) beats INT2 H6 (5.9%). **INT2 was worse at every budget tested.** INT3 buys more units, but those units did not translate into success.

## QAT

PTQ-only training (`abl_ptq_only`) gives 47.7% against 65.0% with QAT, a difference of −17.4 pp (p_holm 5.9e-10). This confirms SONAPSE-PICO P10 at a much smaller width, where the effect is about 3× larger.

## Fake-quant fidelity

QAT uses the exporter's exact rule:
* per-row scale = max|w| / qmax, rounded to f16;
* codes use round-half-to-even and are clamped to ±qmax.

So the dev score measured during training on the exported file *is* the deployed model's score (`train.evaluate_bytes`).
