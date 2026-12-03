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

`students/` holds every pilot-campaign model and its training record (`*.pico.json`).

## Usage

```python
from ascent.policy import GRUAgent          # pip install -r requirements.txt; PYTHONPATH=src
agent = GRUAgent.from_file("finalists/ascent_core28_5k.pico")
agent.reset(1); action = agent.step(obs[None, :])   # obs: (55,) float32 in {0,1}
```

C99: build `runtimes/c99` (`python -m ascent.runtime.build`), then `ascent_cli info|run|bench|sizes|selftest <model>`.

## Intended use and limits

These models are research artefacts for studying compression and robustness in a toy environment. They are not for control of real systems. Each model comes from one training seed, and the training environment is a single synthetic family. The sensory gate assumes a static map. v2 models are dequantised to FP32 by the current C runtime. Full details are in `reports/LIMITATIONS.md` in the evidence dataset.

## Training

DAgger with MapperExpert (non-privileged) action labels, plus KD from the teacher at T=2, causal-unit initialisation with ridge reconstruction, BPTT, and exporter-exact QAT. No reinforcement learning was used, and no privileged information is used at inference.
