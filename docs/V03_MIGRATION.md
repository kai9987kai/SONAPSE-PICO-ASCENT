# Migrating from v0.2 to v0.3

**Nothing needs to change.** Every v0.2 command, flag, model and output is unchanged, and new behaviour is opt-in. The regression gate checks this (`reports/REGRESSION_REPORT.md`).

## New and optional
| Want | v0.3 command |
|---|---|
| Build the original-filter runtime | `python -m ascent.runtime.build --tags orig` (v0.2: `KeyError`) |
| Run original ASCE past 60 steps | `--tags orig120`; Python `make_filter("asce_original120")` |
| Avoid torus aliasing on worlds > 16 | presets `asce_c854` / `asce_c2180`, tags `c854` / `c2180` |
| Match upstream's reduction flags | `--profile simd` (produces `ascent_cli_<tag>_simd`) |
| Execute v2 models packed | `ascent_cli run m.pico --mode packed-stream [--lazy-bias] [--borrow]` |
| Let the CLI pick | `--mode auto` (v1 → packed, v2 → packed-stream) |
| Verify a PTRC trace | `ascent_cli verify m.pico t.ptrc [--mode …] [--tol 1e-5]` |
| Generate and verify traces | `python -m ascent.runtime.ptrc gen|verify|interop` |
| Memory audit of runtime modes | `python -m ascent.runtime.memaudit` |
| Reproduce without network | `python -m ascent.reproduce --baseline all --offline` (needs local artifacts or `ASCENT_ARTIFACT_CACHE`) |
| Reproducibility certificate | `--certificate path.json` |
| Regression check of your fork | `python -m ascent.regression snapshot --out a.json` on each tree, then `compare --baseline a.json --candidate b.json` |

## Behaviour changes to be aware of
* **`asce_original` beyond its contract.** In Python it now raises `RuntimeError` past 60 steps (or past 120 with `asce_original120`). v0.2 crashed with a NumPy broadcast error. Below the origin it could have wrapped silently.
* **Vendored C runtime** is upstream `f1cea07`. Packed mode now applies i8 and i4 biases, which the v0.2 patch dropped. No ASCENT model has such biases, so ASCENT outputs are identical.
* **`ascent_cli info`** has extra JSON keys. Existing keys are unchanged.
* **`ascent.reproduce`** exits with status 1 when counts do not match (v0.2 always exited 0). It now raises `ArtifactError` on a bad artifact before writing anything.
* **`ascent.reproduce`** prefers the vendored, licensed `third_party/argon/ego_consensus_eval.py`. Its wrapper class is AST-identical to the previously downloaded pinned copy.
