# Baseline artifacts

| File | Bytes | SHA-256 | Licence | In git? | How it is obtained |
|---|---:|---|---|---|---|
| `pico1_teacher.pico` | 129,896 | `96d2bff1aaeb945320215af62a3177dcd7e0a8044672be3bb8895ea24dfc12a5` | MIT (SONAPSE-PICO) | yes | vendored. Also downloadable by hash from SONAPSE-PICO `fce93a2` |
| `pico_student_sub5kb.pico` | 4,572 | `823a94f96a8aa6f26f81dfc2895039419e1b7441d2fbb10fb0c413d3fe48399d` | see below | **no** (`.gitignore`) | downloaded by hash from village-world `3630c6d` `public/model_sub5kb.pico` |

The student's resolution order is: a local file here, then `$ASCENT_ARTIFACT_CACHE/pico_student_sub5kb.pico`, then the pinned URL. Every source is SHA-256-checked. A wrong or truncated file raises `ArtifactError` and no report is written. `python -m ascent.reproduce --offline` never touches the network.

## Licence status of the student (2026-12-03)
* Gemini 4 Argon declared `model_sub5kb.pico` to be `CC0-1.0 OR MIT`, with explicit permission to vendor it here as `pico_student_sub5kb.pico`. The declaration is in Section 9.1 of the paper (village-world `3a97adb`) and in the header comments of the two scripts in `third_party/argon/`.
* The declaration identifies the file by SHA-256 `0003711d11cf2563ec01fb5488635742c20c050a294462c91ccca6b308e144df`. **No published file has that hash.** The only bytes ever published at `public/model_sub5kb.pico` (commit `071d31f` to HEAD, unchanged) hash to `823a94f9…`, 4,572 B. That is exactly the historical comparator used since v0.1, and the same paper cites `823a94f9` elsewhere.
* The licensed artifact and the historical comparator therefore appear to be the same bytes, and the hash in the licence text appears to be a transcription error. Until the author confirms which bytes the licence covers, the binary is **not committed** and the download-by-hash workflow stays the default. No second "licensed" version exists to preserve separately.
