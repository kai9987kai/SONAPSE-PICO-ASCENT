# v0.3 regression report

**Verdict: PASS, 0 regressions** (`python -m ascent.regression compare`, `evidence/manifests/V03_REGRESSION_RESULT.json`; the generated detail is in `reports/generated/REGRESSION_COMPARISON.md`).

The gate fails if any of the following happens between baseline and candidate:
* a model's bytes change, or a model is removed;
* a historical evidence file changes or is removed;
* a CLI option is removed;
* a build tag, filter preset, environment variant, family or split is removed, or a split's seed list changes;
* a web element id is removed;
* the passed-test count falls, or any test fails;
* C probe outputs change: actions, gates, or logits beyond 1e-6 against the baseline's own build.

| Check | Baseline `8ea27f1` | Candidate (v0.3 working tree) |
|---|---|---|
| Models | 49 | 49, all bytes identical |
| Historical evidence | 32 | 32, identical (line endings normalised) |
| Tests | 43 passed, 1 skipped | 126 passed, 1 skipped |
| C probe | 42 runs | 42 runs, actions and gates identical, max \|Δlogit\| = 0 vs the baseline's own build |
| Registry | 6 tags, 7 presets | +orig, orig120, c854, c2180; +asce_c854, asce_c2180 |

## Additions (18)
New features are opt-in; defaults are unchanged.
* **Evidence:** seven new files.
* **CLI options:** `reproduce --offline/--out/--certificate` and `runtime.build --profile/--upstream-cli`.
* **Build tags:** four new.
* **Filter presets:** two new.

The `ascent_cli` binary gained flags and commands (`--mode`, `--lazy-bias`, `--borrow`, `--tol`, `verify`). The snapshot does not track them because it reads only Python CLIs; they are covered by `tests/test_v03_runtime.py`.

## Recognised changes that are not regressions
* `vendor/pico_runtime.c` now equals upstream `f1cea07`. The C probe confirms that execution of every ASCENT model is bit-identical.
* `info` JSON gained keys. No keys were removed or renamed.
* `reports/generated/EVALUATIONS.md` gained a section for the new big17 evaluation. The existing sections are byte-identical.
