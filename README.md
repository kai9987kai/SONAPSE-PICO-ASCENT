# SONAPSE-PICO-ASCENT

A reproducible research platform for **ultra-compact recurrent GridWorld agents**. It covers four things:
* exact reproduction of the PICO-1 teacher (129,896 B) and Argon's 4,572 B student;
* a distillation ladder from 444 B to 9.8 KB;
* a sensory consensus filter compressed from 4,112 B to 548 B with no measured loss;
* a parity-verified C99 runtime, a browser lab, and a statistics-first evidence trail.

> **Status: v0.2 research release.** Each finalist recipe has 3 training seeds, and the table below shows the frozen seed-0 models. Quote the seed means in [reports/REPLICATES_REPORT.md](reports/REPLICATES_REPORT.md). Read [reports/LIMITATIONS.md](reports/LIMITATIONS.md) before quoting numbers.

## Results (locked final split, 4,096 unseen layouts; opened only after the finalists were frozen)

| Model | File bytes | Clean | 5% flip noise + 548 B gate |
|---|---:|---:|---:|
| `ascent_pico4_512` (GRU-4, v2 INT3) | 444 | 25.0% | 22.0% |
| `ascent_nano9_1k` (GRU-9, v2 INT3) | 955 | 35.1% | 27.6% |
| `ascent_micro14_2k5` (GRU-14, v1 INT4) | 2,480 | **60.5%** | 50.5% |
| Argon student (historical, not redistributed) | 4,572 | 52.1% | 41.6% |
| **`ascent_core28_5k`** (GRU-28, v1 INT4) | 4,888 | **67.7%** | **56.8%** |
| `ascent_core28n_5k` (noise-aware) | 4,888 | 63.6% | 50.7% (36.3% with no filter) |
| `ascent_plus52_10k` (GRU-52, v2 INT4) | 9,774 | 74.5% | 61.9% |
| PICO-1 teacher | 129,896 | 80.1% | 69.7% |

* `ascent_core28_5k` beats the historical sub-5 KB student by **+15.6 pp [+13.8, +17.4]** (paired McNemar p≈1e-61). This replicates on all 3 training seeds (seed mean 68.0 ± 0.8%).
* `ascent_micro14_2k5` usually beats it at **54% of the bytes** (2 of 3 training seeds; seed mean 57.1 ± 3.9%).
* The compact gate (548 B of state) gives outcomes identical to the original 4,112 B gate on the teacher at every noise level tested.

Also in v0.2:
* environment families B, D, E, F and G as zero-shot transfer tests (`src/ascent/families.py`);
* an MPMC predictive memory core with a prediction-error gate (`src/ascent/mpmc.py`);
* a continual-learning protocol comparing naive, EWC and replay.

Full write-up: [reports/EXECUTIVE_SUMMARY.md](reports/EXECUTIVE_SUMMARY.md) and [reports/SCIENTIFIC_REPORT.md](reports/SCIENTIFIC_REPORT.md).

## v0.3 (in development): runtime correctness and native packed inference

Everything below is opt-in. v0.2 commands, models and outputs are unchanged, and the regression gate checks that ([reports/REGRESSION_REPORT.md](reports/REGRESSION_REPORT.md)).

* **Upstream runtime fix integrated.** The vendored C runtime is now byte-identical to `sonapse-pico-c99` `f1cea07` (Gemini 4 Neon). That commit fixes packed-mode decoding of f16, i8 and i4 biases. The 2,287-action Core28 benchmark was reproduced locally in Python, JS and 8 C modes ([reports/UPSTREAM_C99_INTEGRATION.md](reports/UPSTREAM_C99_INTEGRATION.md)).
* **Native packed v2 kernel.** `ascent_cli … --mode packed-stream [--lazy-bias] [--borrow]` runs INT2/3/4/8 weights without expanding them, with results bit-identical to FP32 expansion. Measured RAM with c548:
  * Plus52: 71,660 B → 13,362 B, or 2,324 B plus 9,774 B of flash when borrowed;
  * Pico4: 980 B when borrowed.
  Details: [reports/V03_MEMORY_AUDIT.md](reports/V03_MEMORY_AUDIT.md), [docs/PACKED_KERNEL_SPEC.md](docs/PACKED_KERNEL_SPEC.md).
* **Cross-runtime traces.** `ascent_cli verify model.pico trace.ptrc` and `python -m ascent.runtime.ptrc gen|verify|interop` use the PTRC format shared with upstream ([docs/RUNTIME_INTEROPERABILITY.md](docs/RUNTIME_INTEROPERABILITY.md)).
* **External review fixes** ([docs/EXTERNAL_REVIEW_RESPONSE.md](docs/EXTERNAL_REVIEW_RESPONSE.md)):
  * strict C99 now builds on Linux;
  * the `orig` build tag works;
  * opt-in 120-step original ASCE (`orig120`, `asce_original120`);
  * larger-torus presets c854 and c2180.
* **Offline, verified reproduction.** `python -m ascent.reproduce --baseline all --offline --certificate cert.json` resolves artifacts locally, then from `ASCENT_ARTIFACT_CACHE`, then by URL, checking every one by hash. A corrupted or missing artifact stops the run before any report is written.
* **External replication.** Gemini 4 Argon's report is recorded with its discrepancies in [reports/EXTERNAL_REPLICATION_REPORT.md](reports/EXTERNAL_REPLICATION_REPORT.md).
* **Regression gate.** `python -m ascent.regression snapshot|compare`.

What v0.3 has and has not done, including the experiments not yet run: [reports/V03_EXECUTIVE_SUMMARY.md](reports/V03_EXECUTIVE_SUMMARY.md). Negative results are in [reports/V03_NEGATIVE_RESULTS.md](reports/V03_NEGATIVE_RESULTS.md). For embedded use, see [docs/EMBEDDED_DEPLOYMENT.md](docs/EMBEDDED_DEPLOYMENT.md); for upgrading, see [docs/V03_MIGRATION.md](docs/V03_MIGRATION.md).

## Layout

```
src/ascent/        Python package: env, corruption, experts, policy, filters, PICO v1/v2, train, campaign, evaluate,
                   benchmark, ablate, audit_memory, report, publish, reproduce, regression,
                   runtime/{build,verify,ptrc,memaudit}
runtimes/c99/      C99 runtime: vendored sonapse-pico-c99 (MIT, upstream f1cea07), packed v2 stream kernel, ASCE filters, PICO v2 loader, CLI
web/               single-file browser lab (web/index.html), built by scripts/build_web.py
configs/           distillation recipes and campaign profiles
models/            baselines/ (teacher; the student is downloaded by hash), students/, finalists/
evidence/          metrics (JSON and Parquet), ablations, manifests (ledger, FREEZE.json)
reports/           narrative reports; reports/generated/ holds the tables made from evidence
docs/              sources, provenance, contributions, PICO v2 spec, model and dataset cards
```

## Quick start

POSIX:

```sh
python -m pip install -r requirements.txt
export PYTHONPATH=src
python -m ascent.reproduce --baseline all     # fetches the baselines by SHA-256, checks every historical count
python -m pytest -q
python -m pip install ziglang                 # C compiler when no gcc/clang is available
python -m ascent.runtime.build --tags c548 c292 c100 orig
python -m ascent.runtime.verify               # Python vs C parity
python scripts/build_web.py                   # then open web/index.html
```

PowerShell:

```powershell
python -m pip install -r requirements.txt
$env:PYTHONPATH = "src"
python -m ascent.reproduce --baseline all
python -m pytest -q
python -m pip install ziglang
python -m ascent.runtime.build --tags c548 c292 c100 orig
python -m ascent.runtime.verify
python scripts/build_web.py
```

### Train, select, evaluate

```sh
python -m ascent.train --config configs/distillation/core.yaml --seed 0 --out models/students/my.pico
python -m ascent.campaign --profile pilot --resume --workers 4          # resumable, ledgered, disk/RAM guarded
python -m ascent.evaluate --suite validation --n 512 --noise 0 0.05 --agents teacher models/students/my.pico+asce_c548
python -m ascent.ablate --campaign standard --skip-train
python -m ascent.benchmark --split public_test --n 256
python -m ascent.audit_memory --model models/finalists/ascent_core28_5k.pico
python -m ascent.report                                                 # regenerates reports/generated/*.md
python -m ascent.campaign --profile replicates --workers 6              # training seeds 1-2 of every finalist
python -m ascent.campaign --profile extensions --workers 6              # MPMC + continual learning
python experiments/extensions_eval.py freeze|replicates|mpmc|continual|summary
python -m ascent.evaluate --suite ood --n 512 --variant survival        # families: narrow survival explore keydoor continuous
```

Agent specs take the form `policy[+filter]`:
* **policy:** `teacher`, `student`, `expert`, `random`, `heuristic`, `oracle` (privileged; reference only), or a path to a `.pico` file.
* **filter:** `asce_original`, `asce_c1060`, `asce_c548`, `asce_c420`, `asce_c292`, `asce_c164` or `asce_c100`.

### Evaluation splits

| Split | Seeds | Use |
|---|---|---|
| train | 10,000–900,000 | training only |
| dev | 1,000,000+512 | checkpoint selection |
| validation | 1,500,000+1,024 | finalist selection |
| public_test | 2,600,000+2,048 | reporting |
| ood | 2,700,000+1,024 | variant worlds |
| locked_final | 3,200,000+4,096 | refused unless `evidence/manifests/FREEZE.json` lists the model's SHA-256 |

## Integrity rules followed

* No privileged information is used at inference. The oracle is a reference only.
* Seeds were not chosen after the fact. Finalists were frozen by a rule written before any test evaluation; see `FREEZE.json`.
* Reproduced, new, provisional and not-done results are labelled separately.
* Model size is kept apart from memory; see [reports/MEMORY_AUDIT.md](reports/MEMORY_AUDIT.md).
* Argon's student states no licence. It is fetched by hash for comparison and never redistributed. The gate was re-implemented and verified for parity.
* No paid compute was used. Everything ran on one laptop CPU.

## Licence and attribution

MIT (see [LICENSE](LICENSE)). The PICO-1 teacher and `sonapse-pico-c99` are MIT, from SONAPSE-PICO. Argon's evaluation scripts are vendored in `third_party/argon/` under their declared `CC0-1.0 OR MIT` licence. Argon's gate and student method are credited in [docs/CONTRIBUTIONS.md](docs/CONTRIBUTIONS.md) and [docs/SOURCE_PROVENANCE.json](docs/SOURCE_PROVENANCE.json). To cite this work, see [CITATION.cff](CITATION.cff).

## Hugging Face

* Models: [Kai9987kai/SONAPSE-PICO-ASCENT](https://huggingface.co/Kai9987kai/SONAPSE-PICO-ASCENT)
* Evidence: [Kai9987kai/SONAPSE-PICO-ASCENT-Evidence](https://huggingface.co/datasets/Kai9987kai/SONAPSE-PICO-ASCENT-Evidence)
