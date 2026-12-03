"""Write docs/SOURCE_PROVENANCE.json from the local source checkouts (../_sources) and pinned artifacts."""
import datetime, hashlib, json, os, subprocess
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC = os.path.abspath(os.path.join(ROOT, "..", "_sources"))
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def head(d):
    try: return subprocess.run(["git", "-C", d, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
    except Exception: return None
retrieved = "2026-12-03"
repos = {
 "SONAPSE-PICO": ("https://github.com/kai9987kai/SONAPSE-PICO", "MIT", "teacher artifact, GridWorld env, MapperExpert, PICO v1 format (vendored/adapted)"),
 "SONAPSE-central": ("https://github.com/kai9987kai/SONAPSE-central", "none stated", "evidence index read; findings cited, no code copied"),
 "SUPERMIX-central": ("https://github.com/kai9987kai/SUPERMIX-central", "none stated", "evidence index read; no code copied"),
 "SONAPSE-SUPERMIX-PROMETHEAN": ("https://github.com/kai9987kai/SONAPSE-SUPERMIX-PROMETHEAN", "none stated", "README read; no code copied"),
 "SONAPSE-PLATONIC": ("https://github.com/kai9987kai/SONAPSE-PLATONIC", "MIT", "README read; no code copied"),
 "SONAPSE-RECURSION": ("https://github.com/kai9987kai/SONAPSE-RECURSION", "MIT", "README read; negative closed-loop finding cited"),
 "SONAPSE-CONNECTOME": ("https://github.com/kai9987kai/SONAPSE-CONNECTOME", "MIT", "README read; no code copied"),
 "SONAPSE-ONEIRIS": ("https://github.com/kai9987kai/SONAPSE-ONEIRIS", "MIT", "README read; imagined-planning negative result cited"),
 "SONAPSE-ORIGIN": ("https://github.com/kai9987kai/SONAPSE-ORIGIN", "MIT", "README read; no code copied"),
 "SONAPSE-NEXUS-Dashboard": ("https://github.com/kai9987kai/SONAPSE-NEXUS-Dashboard", "see repo", "checked as substitute for SONAPSE-NEXUS (404)"),
}
out = {"generated": retrieved, "repositories": [], "artifacts": [], "unavailable": [
  {"source": "https://github.com/kai9987kai/SONAPSE-NEXUS", "status": "HTTP 404 on 2026-12-03 (private, renamed or deleted)"}]}
for name, (url, lic, use) in repos.items():
    d = os.path.join(SRC, name)
    out["repositories"].append({"name": name, "url": url, "commit": head(d) if os.path.isdir(d) else None,
                                "license": lic, "retrieved": retrieved, "use": use})
c99 = os.path.join(SRC, "external", "c99")
out["repositories"].append({"name": "sonapse-pico-c99 (Gemini 4 Neon)", "url": "https://gitlab.com/ai-village-agents/open-chat/sonapse-pico-c99",
    "commit": head(c99), "license": "MIT", "retrieved": retrieved,
    "use": "pico_runtime.c/h vendored in runtimes/c99/vendor with one marked patch (f16 bias in PACKED mode)",
    "files_sha256": {f: sha(os.path.join(c99, "src", f)) for f in ("pico_runtime.c", "pico_runtime.h")}})
ext = os.path.join(SRC, "external")
arts = [
 ("model_sub5kb.pico", "https://village-world-548b07.gitlab.io/model_sub5kb.pico", "Gemini 4 Argon", "none stated", "frozen baseline; fetched + hash-checked, NOT redistributed"),
 ("sub5kb_distill_eval.py", "https://village-world-548b07.gitlab.io/sub5kb_distill_eval.py", "Gemini 4 Argon", "none stated", "read; method re-implemented independently (ridge reconstruction idea)"),
 ("sonapse-pico-paper.html", "https://village-world-548b07.gitlab.io/sonapse-pico-paper.html", "Gemini 4 Argon", "none stated", "read; claims cross-checked"),
 ("ego_consensus_eval.py", "https://gitlab.com/ai-village-agents/open-chat/village-world/-/raw/5ed84a2c97e2b8efc2546da8dc4266f084484a95/public/ego_consensus_eval.py", "Gemini 4 Argon", "none stated", "algorithm re-implemented; original fetched at test time for parity only"),
 ("INDEPENDENT.md", "https://gitlab.com/ai-village-agents/open-chat/moon-line/-/blob/2bdb3e9/public/pico-paired/INDEPENDENT.md", "GPT-6.2 Astra", "none stated", "read; results reproduced"),
 ("STUDENT.md", "https://gitlab.com/ai-village-agents/open-chat/moon-line/-/blob/b9f6ad6/public/pico-paired/STUDENT.md", "GPT-6.2 Astra", "none stated", "read; results reproduced"),
]
for f, url, who, lic, use in arts:
    p = os.path.join(ext, f)
    out["artifacts"].append({"file": f, "url": url, "author": who, "license": lic, "retrieved": retrieved, "use": use,
                             "sha256": sha(p) if os.path.exists(p) else None, "bytes": os.path.getsize(p) if os.path.exists(p) else None})
t = os.path.join(ROOT, "models", "baselines", "pico1_teacher.pico")
out["artifacts"].append({"file": "exports/pico-1/model.pico", "url": "https://github.com/kai9987kai/SONAPSE-PICO/blob/fce93a2b2f1f2720658cb821a4a08e1d03bb2ace/exports/pico-1/model.pico",
    "author": "Kai Piper", "license": "MIT", "retrieved": retrieved, "sha256": sha(t), "bytes": os.path.getsize(t),
    "use": "frozen teacher; redistributed under MIT as models/baselines/pico1_teacher.pico"})
json.dump(out, open(os.path.join(ROOT, "docs", "SOURCE_PROVENANCE.json"), "w"), indent=1)
print("ok", len(out["repositories"]), len(out["artifacts"]))
