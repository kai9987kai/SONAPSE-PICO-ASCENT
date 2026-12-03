"""Batched closed-loop rollouts with per-episode records (the unit of paired statistics)."""
from __future__ import annotations

import hashlib
import time

import numpy as np

from . import corruption as C
from .env import VARIANTS, GridWorld


def make_envs(seeds, variant="default", noise=0.0, corr=None, p=0.0):
    from .families import FAMILIES
    if variant in FAMILIES:
        cls, kw, _ = FAMILIES[variant]
    else:
        cls, kw = GridWorld, VARIANTS[variant]
    return [cls(int(s), noise=noise, corruption=C.make(corr, p), **dict(kw)) for s in seeds]


def run(policy, seeds, variant="default", noise=0.0, corr=None, p=0.0, record_actions=False, record_obs=False):
    """Returns dict of per-episode arrays. `noise` = original in-simulator flips (historical protocol);
    `corr`/`p` = ASCENT corruption models (separate RNG stream)."""
    envs = make_envs(seeds, variant, noise, corr, p)
    B = len(envs)
    privileged = getattr(policy, "privileged", False)
    if not privileged:
        policy.reset(B)
    actions = [[] for _ in range(B)]
    obs_log = [[] for _ in range(B)]
    gate = np.zeros(B, bool)
    t0 = time.perf_counter()
    decisions = 0
    for _ in range(max(e.max_steps for e in envs)):
        alive = [i for i, e in enumerate(envs) if not e.done]
        if not alive:
            break
        if privileged:
            acts = {i: policy.act(envs[i]) for i in alive}
        else:
            obs = np.stack([e.obs() for e in envs])  # every env produces obs each step (as the original harness)
            a = policy.step(obs)
            acts = {i: int(a[i]) for i in alive}
            if hasattr(policy, "last_gates"):
                gate[alive] |= policy.last_gates[alive]
            if record_obs:
                for i in alive:
                    obs_log[i].append(obs[i])
        for i in alive:
            envs[i].step(acts[i])
            decisions += 1
            if record_actions:
                actions[i].append(acts[i])
    dt = time.perf_counter() - t0
    out = {
        "seed": np.array([e.seed for e in envs]),
        "success": np.array([e.success for e in envs], bool),
        "collected": np.array([e.collected for e in envs]),
        "n_res": np.array([e.n_res for e in envs]),
        "coverage": np.array([getattr(e, "coverage", np.nan) for e in envs], float),
        "died": np.array([getattr(e, "dead", False) for e in envs], bool),
        "steps": np.array([e.t for e in envs]),
        "fingerprint": [e.fingerprint() for e in envs],
        "decisions": decisions,
        "wall_s": dt,
    }
    if hasattr(policy, "last_gates"):
        out["gate"] = gate
    if record_actions:
        out["actions"] = ["".join("UDLR"[a] for a in acts) for acts in actions]
        out["trace_sha"] = [hashlib.sha256(s.encode()).hexdigest()[:16] for s in out["actions"]]
    if record_obs:
        out["obs"] = obs_log
    return out


def summary(r):
    s = r["success"]
    return {"wins": int(s.sum()), "n": int(len(s)), "success": float(s.mean()),
            "collected_frac": float((r["collected"] / r["n_res"]).mean()), "mean_steps": float(r["steps"].mean())}
