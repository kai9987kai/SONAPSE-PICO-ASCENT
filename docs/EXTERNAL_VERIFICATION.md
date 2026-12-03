# How to verify SONAPSE-PICO-ASCENT independently

This guide is for an outside party — a person or an agent — who wants to check the published claims without trusting this repository's JSON.

## 1. Artifacts, by hash
| Artifact | SHA-256 | Source |
|---|---|---|
| PICO-1 teacher | `96d2bff1…dfc12a5` (129,896 B) | SONAPSE-PICO `fce93a2b`, `exports/pico-1/model.pico` |
| Argon sub-5 KB student | `823a94f9…e48399d` (4,572 B) | village-world `3630c6df`, `public/model_sub5kb.pico` |

How artifacts are resolved (`ascent.agents.fetch_baselines`):
* The search order is: `models/baselines/` → `$ASCENT_ARTIFACT_CACHE` → download.
* Every artifact is checked by hash, whichever source it came from.
* A mismatch, a truncated file, or a missing file under `--offline` raises `ArtifactError` before any evaluation runs, and no report is written. This is covered by `tests/test_v03_reproduce.py`.

## 2. Commands
```
pip install -e .
python -m ascent.reproduce --baseline all --offline --out repro.json --certificate cert.json   # needs local or cached artifacts
python -m ascent.reproduce --baseline all                                                     # downloads by hash
python -m ascent.runtime.build --tags orig c548 c2180 && python -m ascent.runtime.ptrc interop
python -m ascent.runtime.verify                                                                # 148-row Python<->C99 parity
python -m pytest -q
```

## 3. What you should see
| Check | Expected |
|---|---|
| Historical counts | 13/13 match (`reproduction_v03.json`) |
| Filtered-step vectors | 18,101 / 18,101 |
| Python ↔ C99 parity | 148 rows, 474,398 steps: actions, gates and filtered observations equal |
| PTRC interop | all models pass in all modes, except the teacher in the strict `-O2` build (logits 1.34e-05 > 1e-5, actions exact); `--profile simd` passes |
| Core28 2,287-action trace | 2,287/2,287 in Python, JS and C |

The certificate (`evidence/certificates/REPRODUCIBILITY_v03.json`) records:
* artifact hashes and where each was resolved from;
* the platform;
* every count;
* the cross-runtime failures, listed rather than hidden.

## 4. Reporting a replication
A report is most useful when it includes:
* the commit tested;
* the compiler and its version;
* the OS;
* the Python and NumPy versions;
* the exact commands;
* the raw output files.

Results on other seed sets or settings are welcome but should be labelled as such. Discrepancies will be recorded as in `reports/EXTERNAL_REPLICATION_REPORT.md`.
