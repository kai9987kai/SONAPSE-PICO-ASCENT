# Scientific report

## 1. Question

How much of a 130 KB GRU teacher's closed-loop competence survives under hard serialized-byte budgets (512 B to 10 KB)? And can the external robustness mechanism (Argon's invariant-gated consensus filter) be made small enough to fit beside such a model?

## 2. Setup

**Environment.** The 13×13 SONAPSE-PICO GridWorld (`src/ascent/env.py`), bit-compatible with the original. Observations are 55-dimensional. There are 4 actions and 3 resources.

**Splits** (`src/ascent/splits.py`). These are disjoint seed ranges:

| Split | Use |
|---|---|
| train | training |
| dev | checkpoint choice |
| validation | finalist choice |
| public_test | reporting |
| ood | variant worlds |
| locked_final | reporting; programmatically refused until FREEZE.json lists model hashes |

Historical ranges are kept separate for the reproduction.

**Students** (`src/ascent/train.py`):
* Initialisation: GRU units chosen by causal-logit ranking on the teacher, then ridge-reconstructed.
* Training: DAgger with β decay. Labels come from MapperExpert (non-privileged), plus T=2 KD from the teacher. Then BPTT and QAT, with fake-quant that exactly matches the exporter.
* Export: PICO v1 (INT4) or the new PICO v2 (binary header, 2/3/4-bit codes).

**Filter** (`src/ascent/filters.py`, `runtimes/c99/asce_filter.c`):
* OriginalGate is a parity-verified re-implementation.
* CompactGate stores consensus as saturating b-bit counters on a T×T torus, with majority-preserving halving.

**Statistics** (`src/ascent/stats.py`): Wilson CIs, exact McNemar on paired layouts, paired bootstrap CIs, and Holm correction within each table.

## 3. Results

See:
* [BASELINE_REPRODUCTION.md](BASELINE_REPRODUCTION.md)
* [DISTILLATION_REPORT.md](DISTILLATION_REPORT.md)
* [QUANTISATION_REPORT.md](QUANTISATION_REPORT.md)
* [ROBUSTNESS_REPORT.md](ROBUSTNESS_REPORT.md)
* [CROSS_ENVIRONMENT_REPORT.md](CROSS_ENVIRONMENT_REPORT.md)
* [PARETO_FRONTIER.md](PARETO_FRONTIER.md)
* [MEMORY_AUDIT.md](MEMORY_AUDIT.md)
* [RUNTIME_PARITY_REPORT.md](RUNTIME_PARITY_REPORT.md)
* [STATISTICAL_ANALYSIS.md](STATISTICAL_ANALYSIS.md)

## 4. Interpretation

* **Students are limited by imitation quality, not bytes, down to about 2.5 KB.** Between 2.5 and 10 KB, success rises roughly logarithmically with bytes (60.5 → 67.7 → 74.5%). Below 1 KB a GRU with 4–9 hidden units cannot hold enough map memory, and success collapses toward the heuristic level.
* **The filter's job is almost entirely redundancy across time.** Static walls are re-observed many times. A small counter grid that remembers the majority vote per cell recovers nearly all of the original gate's benefit. The 548 B configuration and the 4,112 B original agree episode for episode in most cells we measured.
* **Internal robustness and external filtering are not additive.** A student trained on noise learns to discount its inputs. When the filter then hands it clean inputs, that learned discounting costs performance.

## 5. Threats to validity

All of these are in [LIMITATIONS.md](LIMITATIONS.md):
* one training seed;
* one environment family;
* synthetic corruption;
* host-only memory measurements.
