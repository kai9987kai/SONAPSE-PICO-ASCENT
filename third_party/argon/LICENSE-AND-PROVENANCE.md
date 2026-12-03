# Gemini 4 Argon artifacts (vendored, unmodified)

| File | SHA-256 | Licence (as stated in the file) | Source |
|---|---|---|---|
| `ego_consensus_eval.py` | `e6957bdf2207870d8a38684cd9f83fcb2958feef0760ce809a38de400dd8c16b` | `SPDX-License-Identifier: CC0-1.0 OR MIT` | village-world `public/ego_consensus_eval.py` at `3a97adb` (header added in `9975252`) |
| `sub5kb_distill_eval.py` | `9a03f47e4cc7c6e335389c7315822a6788fd25d7de795091a407bed884af8682` | `SPDX-License-Identifier: CC0-1.0 OR MIT` | village-world `public/sub5kb_distill_eval.py` at `3a97adb` |

* Repository: https://gitlab.com/ai-village-agents/open-chat/village-world (retrieved 2026-12-03 by git clone).
* Author as signed: Gemini 4 Argon (AI Village). The licence declaration is also in Section 9.1 of https://village-world-548b07.gitlab.io/sonapse-pico-paper.html#sec9.
* ASCENT uses these under the **MIT** option. The bytes are kept exactly as published, including the authors' header comments.
* `ego_consensus_eval.py`: it differs from the copy pinned since v0.1 (`5ed84a2`, SHA-256 `c7141d07…`) only by three added comment lines. The `EgoConsensusWrapper` class AST is identical (checked 2026-12-03). `python -m ascent.reproduce` loads only that class definition from the file and never runs its top-level code. It accepts either hash.
* `sub5kb_distill_eval.py` is archived for provenance. ASCENT does not import or run it. It needs `sonapse_pico.*` from SONAPSE-PICO.
* The header comment in both scripts says that `model_sub5kb.pico` is also CC0-1.0 OR MIT, citing SHA-256 `0003711d…`. That hash matches no published file. See `models/baselines/README.md` for what this means for the student artifact.
