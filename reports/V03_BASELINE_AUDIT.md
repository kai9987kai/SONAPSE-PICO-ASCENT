# v0.3 baseline audit

* **Baseline:** commit `8ea27f1` (v0.2 head), checked out as a clean git worktree. It was snapshotted with `python -m ascent.regression snapshot` before any v0.3 change was merged; the snapshot is `evidence/manifests/V03_BASELINE.json`.
* **Environment:** Windows 11 ARM64, Python 3.12.10 (x64), NumPy 2.4.3, Torch 2.11.0+cpu, zig cc 0.17.1, Node 24.13.1.

## What the snapshot recorded
| Area | Baseline content |
|---|---|
| Models | 49 `.pico` files (baselines, finalists, students), hashed byte-exact |
| Historical evidence | 32 files under `evidence/metrics`, hashed with line endings normalised |
| CLIs | 14 modules; options from `--help` |
| Build tags | c1060 c548 c420 c292 c164 c100 (**`orig` was documented but raised `KeyError`**) |
| Filter presets | asce_original + 6 compact |
| Environment variants / families | 6 / 5 |
| Splits | 10, with the seed lists recorded |
| Web lab | 30 element ids |
| Tests | 43 passed, 1 skipped |
| C probe | own CLI built; `info` + 300-step runs for 7 models × {fp32, packed} × {none, orig, compact} |

The baseline worktree had 8 regenerated reports that were not committed. Their only change was line endings (`core.autocrlf`).

## Defects confirmed at baseline
All 6 engineering items in the external review reproduced:
* strict C99 build fails on glibc and musl;
* the `orig` tag fails;
* the 60-step ASCE limit, and the Python grid crash beyond it;
* aliasing at T=16 on worlds wider than 16;
* packed bias handling: the f16-only patch was incomplete;
* memory: v2 is always expanded.

Details are in `docs/EXTERNAL_REVIEW_RESPONSE.md`. The baseline also has a pre-existing compiler warning in c100 (unused variable). It is unchanged.
