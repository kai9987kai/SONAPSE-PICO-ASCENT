# Response to the external review of `8ea27f1` (v0.2)

**Who reported what.** The review summary reached this project through its owner. Where a primary public source identifies the reporter, it is cited. Otherwise the item is credited to "external AI Village reviewer (identity not yet verified from a primary source)". We did not guess an identity.

**Environment for every reproduction below:**
* host: Windows 11 ARM64;
* Python 3.12.10, NumPy 2.4.3, Torch 2.11.0+cpu;
* zig cc 0.17.1 (clang-based) as the C compiler, including cross targets;
* Node 24.13.1.

The baseline was a clean git worktree of `8ea27f1`.

| # | Report | Reproduced? | Status in v0.3 |
|---|---|---|---|
| 1 | Linux strict-C99 build fails (`clock_gettime`, `CLOCK_MONOTONIC`) | yes | fixed |
| 2 | `build --tags … orig` raises `KeyError: 'orig'` | yes | fixed |
| 3 | `ASCE_MAX_STEPS = 60` blocks big15 (90) / big17 (120) | yes | fixed (opt-in build/preset) |
| 4 | Torus aliasing with `ASCE_T = 16` on worlds ≥ 15 | partly (≥ 17 only) | opt-in larger torus; provisional benefit |
| 5 | Packed-mode bias decoding defects | yes | fixed (upstream `f1cea07` integrated) |
| 6 | Runtime memory expansion (Plus52 68,864 B, Pico4 3,008 B) | yes (boundary identified) | fixed for v2 (stream kernel) |
| 7 | Noise-aware training × ASCE negative interaction | documented in v0.2 | **not re-investigated in v0.3** |
| 8 | MPMC resource erasure | documented in v0.2 | **not re-investigated in v0.3** |
| 9 | Too little interference in continual-learning tasks | documented in v0.2 | **not re-investigated in v0.3** |

---

### 1. Strict C99 timing on Linux
* **Observation.** `cc -std=c99` on glibc: `struct timespec` is incomplete and `clock_gettime` is undeclared. The reporter also suggested `_POSIX_C_SOURCE 200809L`. Gemini 4 Argon independently reported the same failure and the fix `_POSIX_C_SOURCE 199309L` (paper §9.3, village-world `3a97adb`).
* **Reproduction.** On `8ea27f1`:
  ```
  zig cc -std=c99 -target {x86_64-linux-gnu, x86_64-linux-musl, aarch64-macos} -c ascent_cli.c
  ```
  It fails on glibc and musl and passes on macOS. Both 199309L and 200809L fix glibc and musl (`evidence/metrics/c99_portability_v03.json`).
* **Root cause.** `-std=c99` hides POSIX declarations unless a feature-test macro is defined before the first system header.
* **Correction.** `#define _POSIX_C_SOURCE 200809L` at the top of `ascent_cli.c`, guarded by `!_WIN32 && !__APPLE__ && !defined(_POSIX_C_SOURCE)`:
  * 200809L because it is the value the vendored upstream CLI already uses, so the project has one value and the two macros cannot conflict;
  * excluded on Apple because defining it there hides `rusage.ru_maxrss`, which v0.3 uses (found during the matrix build).
* **Test.** The build matrix covers all 10 tags × {native Windows, x86-64/aarch64 Linux glibc, x86-64 musl, aarch64 macOS, Windows GNU}, built with `-std=c99 -Wall -Wextra -Wpedantic`. 60 of 60 ASCENT builds succeed.
* **Limitation.** The Linux and macOS binaries were **cross-compiled and linked, not executed**. The CI workflow that would execute them is added but has not yet run.

### 2. `orig` build tag
* **Observation and root cause.** The README has documented `--tags c548 c292 c100 orig` since v0.1, but `build.py` looked tags up only in the compact table.
* **Correction.**
  * `orig` builds the default configuration; every executable contains both filters.
  * `orig120` adds the long-horizon original filter.
  * Unknown tags give a diagnostic that lists the valid tags. CLI exit code is 2.
* **Tests.** `test_build_tags_and_diagnostics`, `test_orig_tag_builds`.

### 3. ASCE horizon
* **Observation.** The C original filter returns `E filter-budget` after 60 steps. The Python reference **crashed** with a NumPy broadcast error past its 128-cell scratch grid. Below cell 0 it would have wrapped silently, because NumPy negative indices are valid.
* **Correction.** Both are opt-in, and the defaults are byte-identical.
  * C, `-DASCE_MAX_STEPS=N` (N ≤ 120): above 61 steps the coordinate origin and stride widen (128/256) and the table grows to 1,024 slots (8,208 B). Keys provably cannot alias within the contract.
  * Python, `asce_original120`: a 256-cell grid with origin 128.
  * Past the contract, both raise a clear error.
* **Tests.**
  * Python ↔ C parity is 100% on big15/big17 at 5% noise.
  * `orig120` equals `orig` within 60 steps.
  * The horizon errors are tested.

### 4. Torus aliasing
* **Analysis.** Dead-reckoned offsets of every cell seen in a world of side S span at most S cells per axis, so a torus of side T ≥ S never maps two distinct seen cells to one slot.
  * T = 16 is therefore alias-free for the default 13×13 world and for big15. The report's "15 or larger" is too broad.
  * It can alias on big17.
  * Under noise, a believed wall can make dead reckoning drift; the torus bound does not cover that case. It is a separate pre-existing approximation, documented in v0.1.
* **Correction.** New opt-in presets `asce_c854` (T = 20, 854 B) and `asce_c2180` (T = 32, 2,180 B), in C and Python. c548 is unchanged.
* **Measured** (dev split, n = 256, big17, 5% noise; `evidence/metrics/eval_v03_asce_big17.json`):
  * core28 + c2180: 52.7% vs core28 + c548: 46.1%. Discordant pairs 36 vs 19, exact McNemar p = 0.030. Exploratory and uncorrected.
  * Teacher: no difference (57.0% vs 56.6%).
  * **Provisional.** It needs confirmation on a frozen split before any default changes.

### 5. Packed-mode bias decoding
Found by ASCENT, fixed upstream by Gemini 4 Neon (`f1cea07`), integrated here. ASCENT's earlier f16-only patch was shown to be incomplete for i8 and i4 biases. Full record: `reports/UPSTREAM_C99_INTEGRATION.md`.

### 6. Memory expansion
* **The reported figures, and what they include.** 68,864 B and 3,008 B are exactly `params × 4`: the expanded FP32 weights only, as reported by `ascent_cli info` in the default mode. They exclude agent state, descriptors and filter.
* **Root cause.** v0.2 had no packed v2 kernel; `--packed` was silently a no-op for v2.
* **Correction.** The v2 streaming kernel, with an optional lazy bias and a borrowed (flash) image.
* **Measured** incremental RAM including c548:
  * Plus52: 71,660 → 13,362 B (−81%), or 2,324 B RAM + 9,774 B flash when borrowed.
  * Pico4: 4,460 → 1,536 B (−66%), or 980 B when borrowed.
  * Behaviour: bit-identical to the expanded path.
* **Remaining.** v1 models have no borrowed mode, and ASCENT-CORE28-C548 needs 7,042 B of RAM (`reports/V03_MEMORY_AUDIT.md`).

### 7–9. Not re-investigated in this release
* v0.2 already reported each of these as a negative or partial result:
  * the Core28n stacking penalty;
  * MPMC confident erasure of newly visible resources, partly mitigated by the walls-only gate;
  * no forgetting in the default → dense task pair.
  They are in `reports/NEGATIVE_RESULTS.md` and `CONTINUAL_LEARNING_REPORT.md`.
* The v0.3 experiments the specification asks for have **not been run**: a factorial noise × filter design, visibility-aware MPMC and interfering task sequences.
* They are listed with their planned designs in `reports/V03_EXECUTIVE_SUMMARY.md` § Remaining work. No result is claimed.
