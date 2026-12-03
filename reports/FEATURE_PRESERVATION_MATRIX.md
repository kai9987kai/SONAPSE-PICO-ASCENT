# Feature preservation matrix (v0.2 → v0.3)

**Status values**
* **kept**: behaviour is unchanged and verified by the regression gate or by tests.
* **extended**: the old behaviour still works and is the default; the new behaviour is opt-in.

| Feature | v0.2 | v0.3 | Verified by |
|---|---|---|---|
| Baseline reproduction (`ascent.reproduce`) | download by hash | **extended**: local, cache or URL, `--offline`, certificate; historical output identical | `test_v03_reproduce.py`, `reproduction_v03.json` |
| Ego-consensus reference filter | downloaded, pinned | **extended**: vendored licensed copy preferred; AST identical to pinned | `test_vendored_reference_filter_loads_offline` |
| Training, distillation, campaign, ablation, evaluation CLIs | yes | kept | regression CLI snapshot |
| All 49 models | yes | kept (bytes identical) | regression snapshot |
| PICO v1 / v2 containers | Python, JS, C | kept; v2 also packed in C | `test_v03_runtime.py` |
| C99 FP32 and `--packed` (v1) | yes | kept; runtime now upstream `f1cea07` | C probe bit-identical |
| C99 v2 execution | expanded only | **extended**: `--mode packed-stream`, `--lazy-bias`, `--borrow` | 36-combination tests, interop |
| ASCE original filter (60 steps, 4,112 B) | yes | kept; `orig120` and `asce_original120` added | `test_original_gate_horizon`, `test_original_gate_120_matches_60_within_contract` |
| Compact filters c100…c1060 | yes | kept; c854 and c2180 added | registry, parity |
| `--tags` build | compact only | **extended**: `orig`, `orig120`, diagnostics | `test_build_tags_and_diagnostics` |
| `--profile` | — | new; default `strict` = v0.2 flags | `test_build_profiles_keep_v02_defaults` |
| Python ↔ C parity protocol (148 rows) | yes | kept; identical results | `runtime_parity_v03.json` |
| Environment variants (6) and families (5) | yes | kept | registry |
| Splits (10) and seed lists | yes | kept, unchanged | registry |
| Web lab (30 element ids) | yes | kept; no lab changes in v0.3 | regression web ids |
| Memory audit (`ascent.audit_memory`) | yes | kept; `runtime.memaudit` added | CLI snapshot |
| Publishing (`ascent.publish`) | yes | kept; still excludes the unlicensed student | `publish.py` exclusions |
| Historical reports and evidence | yes | kept (32 evidence files identical) | regression snapshot |
