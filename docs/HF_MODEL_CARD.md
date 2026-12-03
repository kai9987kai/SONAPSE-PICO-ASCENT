---
license: mit
tags:
- reinforcement-learning
- imitation-learning
- tiny-ml
- gru
- quantization
- gridworld
library_name: custom
---

# SONAPSE-PICO-ASCENT: ultra-compact GridWorld agents

These are tiny GRU policies for the SONAPSE-PICO 13×13 GridWorld (55-dimensional binary observation, 4 actions), distilled from the 129,896 B PICO-1 teacher. Files use the PICO v1 format (JSON header, INT4) or the PICO v2 format (binary, 2/3/4-bit), and both carry checksums. Code, runtimes and full reports are at <https://github.com/kai9987kai/SONAPSE-PICO-ASCENT>.

## Finalists (frozen before testing; `FREEZE.json`)

| File | Bytes | Format | Locked final clean (n=4,096) | 5% flip noise + c548 gate |
|---|---:|---|---:|---:|
| `finalists/ascent_pico4_512.pico` | 444 | v2 INT3, H=4 | 25.0% | 22.0% |
| `finalists/ascent_nano9_1k.pico` | 955 | v2 INT3, H=9 | 35.1% | 27.6% |
| `finalists/ascent_micro14_2k5.pico` | 2,480 | v1 INT4, H=14 | 60.5% | 50.5% |
| `finalists/ascent_core28_5k.pico` | 4,888 | v1 INT4, H=28 | 67.7% | 56.8% |
| `finalists/ascent_core28n_5k.pico` | 4,888 | v1 INT4, H=28, noise-aware | 63.6% | 50.7% |
| `finalists/ascent_plus52_10k.pico` | 9,774 | v2 INT4, H=52 | 74.5% | 61.9% |
| `baselines/pico1_teacher.pico` (MIT, SONAPSE-PICO) | 129,896 | v1 INT4, H=256 | 80.1% | 69.7% |

For comparison, the historical 4,572 B student (not included; no licence) scores 52.1% clean on the same split.

**Training-seed replicates.** Seeds 1 and 2 of every recipe are in `students/*_s1.pico` and `*_s2.pico`, frozen before testing. Seed means on locked final, clean:

| Recipe | Mean ± sd |
|---|---|
| plus52 | 75.8 ± 1.2% |
| core28 | 68.0 ± 0.8% |
| core28n | 61.5 ± 2.5% |
| micro14 | 57.1 ± 3.9% |
| nano9 | 37.5 ± 3.2% |
| pico4 | 17.0 ± 6.9% |

The seed-0 files above are often the best seed. Quote the means.

`students/` also holds:
* MPMC students (`mpmc28_s*.pico`, plus a 1,000 B INT4 predictive head in `*.mpmc.npz`);
* continual-learning students (`cl_dense_{naive,ewc,replay}_s*.pico`).

`students/` holds every pilot-campaign model and its training record (`*.pico.json`).

## Usage

```python
from ascent.policy import GRUAgent          # pip install -r requirements.txt; PYTHONPATH=src
agent = GRUAgent.from_file("finalists/ascent_core28_5k.pico")
agent.reset(1); action = agent.step(obs[None, :])   # obs: (55,) float32 in {0,1}
```

Browser: download `lab/index.html` and open it locally. It is a single file, works offline, and runs every finalist with the sensory gates.

C99: build `runtimes/c99` (`python -m ascent.runtime.build`), then `ascent_cli info|run|bench|sizes|selftest <model>`. Since v0.3 (in development):
* `ascent_cli verify <model> <trace.ptrc>` checks a cross-runtime trace.
* `--mode packed-stream [--lazy-bias] [--borrow]` runs v2 models without FP32 expansion. For example, Plus52 uses 13,362 B of RAM with c548, compared with 71,660 B expanded.
* The vendored runtime is upstream `sonapse-pico-c99` `f1cea07`.

## Intended use and limits

These models are research artefacts for studying compression and robustness in a toy environment. They are not for control of real systems. Each finalist recipe has three training seeds, and training uses a single synthetic family. Other families are evaluated zero-shot only. The sensory gate assumes a static map. By default the C runtime dequantises v2 models to FP32 (v0.2 behaviour). The opt-in v0.3 packed-stream mode does not, and gives bit-identical results. No model has been tested on a microcontroller. Full details are in `reports/LIMITATIONS.md` in the evidence dataset.

## Training

DAgger with MapperExpert (non-privileged) action labels, plus KD from the teacher at T=2, causal-unit initialisation with ridge reconstruction, BPTT, and exporter-exact QAT. No reinforcement learning was used, and no privileged information is used at inference.
