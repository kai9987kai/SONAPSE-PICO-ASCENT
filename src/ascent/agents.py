"""Agent registry. Spec grammar:  <policy>[+<filter>]
policy: teacher | student | expert | random | heuristic | oracle | path/to/model.pico
filter: asce_original | asce_c1060 | asce_c548 | asce_c420 | asce_c292 | asce_c164 | asce_c100
"""
from __future__ import annotations

import hashlib
import os
import urllib.request

from . import pico, splits
from .experts import BatchExpert, HeuristicPolicy, OracleBFS, RandomPolicy
from .filters import FilteredAgent, make_filter
from .policy import GRUAgent

BASE = os.path.join(splits.ROOT, "models", "baselines")
TEACHER = os.path.join(BASE, "pico1_teacher.pico")
STUDENT = os.path.join(BASE, "pico_student_sub5kb.pico")
TEACHER_SHA = "96d2bff1aaeb945320215af62a3177dcd7e0a8044672be3bb8895ea24dfc12a5"
STUDENT_SHA = "823a94f96a8aa6f26f81dfc2895039419e1b7441d2fbb10fb0c413d3fe48399d"
TEACHER_URL = "https://raw.githubusercontent.com/kai9987kai/SONAPSE-PICO/fce93a2b2f1f2720658cb821a4a08e1d03bb2ace/exports/pico-1/model.pico"
STUDENT_URL = ("https://gitlab.com/ai-village-agents/open-chat/village-world/-/raw/"
               "3630c6dfaf5b99705634a263e05ae208732e72cb/public/model_sub5kb.pico")


class ArtifactError(RuntimeError):
    """A frozen baseline artifact is missing, unreachable or corrupted; no benchmark may be reported."""


def fetch_baselines(offline=False):
    """Verify the frozen historical artifacts, downloading by hash when absent (unless offline). Resolution order:
    models/baselines/<file> (vendored or previously fetched), then $ASCENT_ARTIFACT_CACHE/<file>, then the pinned URL.
    Every path is SHA-256-checked; a wrong or truncated file raises ArtifactError and is never used. The student is
    fetched from its original publication rather than redistributed (see models/baselines/README.md for status)."""
    os.makedirs(BASE, exist_ok=True)
    out = {}
    cache = os.environ.get("ASCENT_ARTIFACT_CACHE")
    for path, url, sha in ((TEACHER, TEACHER_URL, TEACHER_SHA), (STUDENT, STUDENT_URL, STUDENT_SHA)):
        name, source = os.path.basename(path), "local"
        if not os.path.exists(path) and cache and os.path.exists(os.path.join(cache, name)):
            data = open(os.path.join(cache, name), "rb").read()
            if hashlib.sha256(data).hexdigest() != sha:
                raise ArtifactError(f"{os.path.join(cache, name)}: sha256 does not match frozen {sha}")
            open(path, "wb").write(data)
            source = "cache"
        if not os.path.exists(path):
            if offline:
                raise ArtifactError(f"{name} is not available locally and --offline forbids downloading it from {url}")
            try:
                with urllib.request.urlopen(url, timeout=60) as r:
                    data = r.read()
            except OSError as e:
                raise ArtifactError(f"cannot download {name} from {url}: {e}") from e
            if hashlib.sha256(data).hexdigest() != sha:
                raise ArtifactError(f"checksum mismatch for {url}")
            open(path, "wb").write(data)
            source = "download"
        got = pico.sha256_file(path)
        if got != sha:
            raise ArtifactError(f"{path}: sha256 {got} != frozen {sha} (corrupted or substituted; delete it to refetch)")
        out[name] = {"sha256": got, "bytes": os.path.getsize(path), "source": url, "resolved_from": source}
    return out


def make(spec: str, seed=0):
    pol, _, filt = spec.partition("+")
    if pol == "teacher":
        a = GRUAgent.from_file(TEACHER, "teacher")
    elif pol == "student":
        a = GRUAgent.from_file(STUDENT, "student")
    elif pol == "expert":
        a = BatchExpert(seed)
    elif pol == "random":
        a = RandomPolicy(seed)
    elif pol == "heuristic":
        a = HeuristicPolicy(seed)
    elif pol == "oracle":
        if filt:
            raise ValueError("oracle is privileged; no filter")
        return OracleBFS()
    else:
        p = pol if os.path.isabs(pol) else os.path.join(splits.ROOT, pol)
        a = GRUAgent.from_file(p, os.path.splitext(os.path.basename(pol))[0])
    if filt:
        parts = filt.split(",")
        mp = [x for x in parts if x.startswith("mpmc")]
        rest = [x for x in parts if not x.startswith("mpmc")]
        pre = make_filter(rest[0]) if rest else None
        if mp:
            from .mpmc import MPMCAgent, load_head
            p = pol if os.path.isabs(pol) else os.path.join(splits.ROOT, pol)
            w = mp[0].startswith("mpmcw")
            conf = int(mp[0][5 if w else 4:] or 90) / 100
            return MPMCAgent(a, load_head(p), conf=conf, pre=pre, walls_only=w)
        return FilteredAgent(a, pre)
    return a


def describe(spec):
    pol, _, filt = spec.partition("+")
    d = {"spec": spec}
    path = {"teacher": TEACHER, "student": STUDENT}.get(pol, pol if pol.endswith(".pico") else None)
    if path:
        p = path if os.path.isabs(path) else os.path.join(splits.ROOT, path)
        hdr, t = pico.load(p)
        d.update({"model_bytes": os.path.getsize(p), "sha256": pico.sha256_file(p), "params": pico.param_count(t),
                  "hidden": int(t["w_hh"].shape[1]), "format": hdr.get("format", "pico v1")})
    if filt:
        rest = [x for x in filt.split(",") if not x.startswith("mpmc")]
        d["filter_state_bytes"] = make_filter(rest[0]).state_bytes if rest else 0
        if "mpmc" in filt and path:
            from .mpmc import head_bytes
            d["mpmc_head_bytes"] = head_bytes(p)
    return d
