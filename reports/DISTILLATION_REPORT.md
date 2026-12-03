# Distillation

**Recipe** (`configs/distillation/ladder.yaml`):
* 8 DAgger rounds × 1,024 episodes, with β decaying from 1 toward 0.
* MapperExpert action labels on the clean stream.
* KD from the teacher at T=2 with w_kd=0.5.
* 10 epochs per round on a capped 8,000-episode buffer.
* QAT from round 4.
* Checkpoint selection on dev clean success after *export*, so the selected file is exactly the one evaluated.

## Pilot ladder (validation, 512 layouts; selection evidence)

| Student | Format | Bytes | Clean | 5% flip | 5% flip + c548 |
|---|---|---:|---:|---:|---:|
| plus52_v2i4 | v2 INT4 H52 | 9,774 | 74.2% | 9.8% | 61.7% |
| core28_v1 | v1 INT4 H28 | 4,888 | 66.2% | 11.3% | 57.8% |
| core37_v2i3 | v2 INT3 H37 | 4,851 | 66.2% | 11.3% | 51.8% |
| core_teacherlabel_s0 | v1 INT4 H28 | 4,888 | 66.0% | 14.1% | 55.1% |
| core_s0 | v1 INT4 H28 | 4,888 | 65.0% | 11.3% | 55.7% |
| core28_v1_noise | v1 INT4 H28 | 4,888 | 64.3% | 35.5% | 48.6% |
| core48_v2i2 | v2 INT2 H48 | 4,984 | 53.5% | 9.8% | 43.9% |
| micro14_v1 | v1 INT4 H14 | 2,480 | 60.4% | 10.9% | 49.2% |
| micro21_v2i3 | v2 INT3 H21 | 2,409 | 53.5% | 11.7% | 45.3% |
| nano9_v2i3 | v2 INT3 H9 | 955 | 36.5% | 9.0% | 24.6% |
| nano12_v2i2 | v2 INT2 H12 | 979 | 25.0% | 8.2% | 18.2% |
| pico4_v2i3 | v2 INT3 H4 | 444 | 25.8% | 9.0% | 20.5% |
| pico6_v2i2 | v2 INT2 H6 | 501 | 5.9% | 1.0% | 5.3% |
| *Argon student* | v1 INT4 H24 | 4,572 | 52.1% | 11.7% | 44.3% |
| *teacher* | v1 INT4 H256 | 129,896 | 82.0% | 9.8% | – |

The finalists are frozen in `evidence/manifests/FREEZE.json`, using the rule recorded there. Their test results are in [PARETO_FRONTIER.md](PARETO_FRONTIER.md).

## Mechanism ablations [P] (validation, Holm-corrected, single seed)

| Mechanism | Δ clean | Label |
|---|---:|---|
| QAT → PTQ only | −17.4 pp | **Harmful** to remove (QAT supported) |
| DAgger → behaviour cloning only | −4.5 pp [−9.6, +0.6] | Inconclusive |
| Causal + ridge init → random | −1.4 pp | Neutral |
| MapperExpert labels → teacher-logit labels | +1.0 pp | Neutral |
| 6×768 → 8×1024 DAgger | +1.2 pp | Neutral |

The full table is in `reports/generated/ABLATIONS.md`.

## Why the student improved over Argon's

There was no single isolated cause; the ablations above are each neutral apart from QAT. Compared with Argon's recipe, ASCENT changes three things together:

* QAT with exporter-exact fake-quant;
* expert labels plus KD;
* a larger hidden size (28 vs 24), made affordable by f16 biases.

Single-seed ablations cannot apportion the +15.6 pp. Multi-seed work would be needed.
