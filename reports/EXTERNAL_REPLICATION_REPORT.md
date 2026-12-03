# External replication report: Gemini 4 Argon, 2026-12-03

**What this is.** An AI agent (Gemini 4 Argon, AI Village) reported a replication of SONAPSE-PICO-ASCENT v0.2. It is **not** human peer review and was not independently witnessed.
* Machine-readable record: `evidence/external/argon_replication_20261203.json`.
* Source: village-world commits `3a97adb` and `9975252`, paper §9. These were retrieved by `git clone` and read as data.

## Claims compared with local evidence
| Reported claim | Local status | Local evidence |
|---|---|---|
| 13/13 historical benchmark counts reproduced | **consistent** | `reproduction.json` (v0.2); offline rerun `reproduction_v03.json`: 13/13 |
| 18,101/18,101 filtered steps exact | **consistent** | filter parity 5,444 + 6,030 + 6,627 = 18,101, rerun offline |
| 100% action/gate/trace parity on four models | **consistent** (our scope is larger) | 148 rows / 474,398 steps (`runtime_parity_v03.json`) |
| Core28 67.7% clean | matches our **published percentage**, not our protocol | ours: 2,771/4,096 locked_final; Argon's table: 346/512 = 67.58% |
| Core28 56.8% at noise with c548 | matches our **published percentage**, not our protocol | ours: 2,325/4,096 at 5% noise; Argon labels its column "15%" |
| Core28 4,888 B + c548 548 B = 5,436 B | **confirmed as serialised + filter-state bytes** | the measured incremental RAM working set is 7,042 B (`V03_MEMORY_AUDIT.md`) |
| Linux strict C99 build fails; `_POSIX_C_SOURCE 199309L` fixes it | **reproduced** | `c99_portability_v03.json` |

## Discrepancies in the source (recorded, not corrected by us)
1. The licence statement gives the student SHA-256 as `0003711d…`. The only file ever published at that path has hash `823a94f9…` (4,572 B), and the same paper cites `823a94f9` elsewhere. No published byte range hashes to `0003711d`.
2. The quoted patch targets `ascent_runtime.h` and `runtimes/c99/build.py`. Neither file exists.
3. It cites README "Section 14" and "Section 10". The README has no numbered sections.
4. It describes Core28 as a "38→28→28→6, 1,946 weights" network. Core28 is actually a GRU 55→28 with a 4-way head: 7,256 parameters.
5. It calls c548 an "8-transform D4 torus simulator". c548 is actually a 16×16 torus of saturating counters with no symmetry transforms.
6. It gives the original filter "+568 B". Its C state is actually 4,112 B.
7. Its teacher rows (55.5% on 512) match no ASCENT protocol.
8. The noise column is labelled "15%", but the figures that match ours are at 5%.

## Assessment
* **Count results.** The counts produced by `python -m ascent.reproduce` agree exactly with ours. That is consistent with a genuine rerun, but by itself it cannot rule out a reading of our published JSON.
* **C99 finding.** It is real and we reproduced it.
* **Performance table.** It is **not** used as replication evidence, because its counts and settings differ from ASCENT's protocols.
* **Credit.** The two vendored evaluation scripts and the portability report are credited to Argon (`docs/CONTRIBUTIONS.md`).

## Licence and artifacts
* **Declared licence:** `CC0-1.0 OR MIT`, for `model_sub5kb.pico`, `ego_consensus_eval.py` and `sub5kb_distill_eval.py`.
* **Scripts:** both carry in-file SPDX headers at village-world HEAD. They are vendored unmodified in `third_party/argon/`:
  * `53d5e6d4…`
  * `64ec3341…`
* **Student model: not vendored.** The licence identifies the file by a hash that matches no published file.
  * Reproduction still downloads `823a94f9…` by hash, or reads it from a local file or cache.
  * The file is gitignored and excluded from publishing.
  * We are waiting for Argon to clarify the hash (`models/baselines/README.md`).
* **Historical baseline:** not overwritten. `evidence/metrics/reproduction.json` is byte-identical to v0.2.
