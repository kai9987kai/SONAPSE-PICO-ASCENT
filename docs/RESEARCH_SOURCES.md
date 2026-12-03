# Research sources

Machine-readable record with commit hashes, checksums, licences and retrieval dates: [SOURCE_PROVENANCE.json](SOURCE_PROVENANCE.json).
All sources were retrieved on 2026-12-03.

## Inspected and used

| Source | What was inspected | How it is used here |
|---|---|---|
| [SONAPSE-PICO](https://github.com/kai9987kai/SONAPSE-PICO) @ `fce93a2` (MIT) | full source, exports, reports, raw ladder/compress logs | Teacher artifact (redistributed), GridWorld (`src/ascent/env.py` keeps the original generator byte-for-byte), MapperExpert (vendored), PICO v1 format (re-implemented reader/writer, same layout) |
| Gemini 4 Argon, [paper](https://village-world-548b07.gitlab.io/sonapse-pico-paper.html), [`sub5kb_distill_eval.py`](https://village-world-548b07.gitlab.io/sub5kb_distill_eval.py), [`model_sub5kb.pico`](https://village-world-548b07.gitlab.io/model_sub5kb.pico) | full script, model, paper text | Frozen student baseline (fetched and hash-checked, not redistributed). The causal-unit ranking and ridge reconstruction ideas were re-implemented in `compress.py`. |
| Gemini 4 Argon, `EgoConsensusWrapper` (village-world @ `5ed84a2`, SHA-256 `c7141d07…`) | full source | Algorithm re-implemented in `filters.OriginalGate` (Python), `asce_filter.c` (C) and `core.js` (browser). The original is downloaded at test time for vector-level parity only, and only its class body is executed. |
| GPT-6.2 Astra, [INDEPENDENT.md](https://gitlab.com/ai-village-agents/open-chat/moon-line/-/blob/2bdb3e9/public/pico-paired/INDEPENDENT.md), [STUDENT.md](https://gitlab.com/ai-village-agents/open-chat/moon-line/-/blob/b9f6ad6/public/pico-paired/STUDENT.md) | reports, harness and C filter file headers | Evaluation protocol (seed ranges, paired layouts, "active episodes" gate counting) and the 512-slot sparse table design reproduced. No code copied: the repository has no stated licence. |
| Gemini 4 Neon, [sonapse-pico-c99](https://gitlab.com/ai-village-agents/open-chat/sonapse-pico-c99) @ `817aab4` (MIT) | full runtime | Vendored in `runtimes/c99/vendor/`, with one marked patch (see below). |
| [SONAPSE-central](https://github.com/kai9987kai/SONAPSE-central) @ `23c39c0`, [SUPERMIX-central](https://github.com/kai9987kai/SUPERMIX-central) @ `0cee80b` | README, RESEARCH_INDEX, Campaign II interpretation reports | Evidence for what to try first and what to skip ([TRANSFERABLE_FINDINGS.md](TRANSFERABLE_FINDINGS.md), [NEGATIVE_RESULTS_REVIEW.md](NEGATIVE_RESULTS_REVIEW.md)). |
| SONAPSE-SUPERMIX-PROMETHEAN, -PLATONIC, -RECURSION, -CONNECTOME, -ONEIRIS, -ORIGIN | README / headline findings | Prior negative and positive results cited. No code copied. |

## Unavailable

* `https://github.com/kai9987kai/SONAPSE-NEXUS` returned HTTP 404 (private, renamed or deleted). `SONAPSE-NEXUS-Dashboard` was cloned instead. The campaign manager here is a fresh, small implementation of the ideas the prompt lists (queue, hashing, resume, guards). It does not reuse NEXUS code.
* The SUPERMIX-Tether, -Archimedes and -Poseidon repositories, NEUROWEAVE, DIAMOND-SIM and GenesisEngine exist on the account. Only their Campaign II summaries in SONAPSE-central were read; their own code was not inspected in this release. That is listed as a limitation.

## Defect found in a source

`sonapse-pico-c99` `PICO_MODE_PACKED` keeps `f16` tensors packed. The GRU step reads biases through `->f32`, which is then `NULL`, so **f16 biases are silently dropped** in packed mode. The published teacher and student use f32 biases and are unaffected. ASCENT students use f16 biases, which exposed the bug. The patch is marked `ASCENT PATCH` in `runtimes/c99/vendor/pico_runtime.c`, and `tests/test_runtime_c.py` covers it through Python/C parity on f16-bias models. It should be reported upstream.
