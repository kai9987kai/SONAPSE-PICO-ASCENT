"""CCFRE - Causal Compression and Functional Reconstruction Engine.

Ranks teacher hidden units by several importance criteria, builds pruned teachers (closed-loop test without
retraining) and initialises students from selected units with ridge reconstruction of the recurrent matrix.

CLI:  python -m ascent.compress --budget-bytes 5000 [--format v1|v2]   (find largest H under a byte budget)
      python -m ascent.compress --rank --out evidence/metrics/ccfre_rankings.json
"""
from __future__ import annotations

import argparse
import json
import os

import numpy as np

from . import pico, splits
from .env import GridWorld
from .policy import GRUAgent, _sig


# ---------------------------------------------------------------- calibration data
def teacher_rollouts(T, seeds, max_steps=60):
    """Teacher acts on clean observations. Returns flat arrays X (obs), Hp (h_prev), Hn (h_next), L (logits)
    over valid (alive) steps, plus per-step episode ids."""
    envs = [GridWorld(s) for s in seeds]
    H = T["w_hh"].shape[1]
    h = np.zeros((len(envs), H), np.float32)
    X, Hp, Hn, L, E = [], [], [], [], []
    for _ in range(max_steps):
        alive = [i for i, e in enumerate(envs) if not e.done]
        if not alive:
            break
        obs = np.stack([e.obs() for e in envs])
        gi = obs @ T["w_ih"].T + T["b_ih"][0]
        gh = h @ T["w_hh"].T + T["b_hh"][0]
        r = _sig(gi[:, :H] + gh[:, :H]); z = _sig(gi[:, H:2 * H] + gh[:, H:2 * H])
        n = np.tanh(gi[:, 2 * H:] + r * gh[:, 2 * H:])
        hn = (1 - z) * n + z * h
        lg = hn @ T["head_w"].T + T["head_b"][0]
        a = lg.argmax(-1)
        X.append(obs[alive]); Hp.append(h[alive]); Hn.append(hn[alive]); L.append(lg[alive]); E.append(alive)
        for i in alive:
            envs[i].step(int(a[i]))
        h = hn.astype(np.float32)
    order = np.argsort(np.concatenate(E), kind="stable")  # episode-major, as Argon's masked (B,T) flattening
    return tuple(np.concatenate(v)[order] for v in (X, Hp, Hn, L))


def _one_step(T, X, Hp, kill=None):
    H = T["w_hh"].shape[1]
    w_hh = T["w_hh"]
    hp = Hp.copy()
    if kill is not None:
        hp[:, kill] = 0
    gi = X @ T["w_ih"].T + T["b_ih"][0]
    gh = hp @ w_hh.T + T["b_hh"][0]
    r = _sig(gi[:, :H] + gh[:, :H]); z = _sig(gi[:, H:2 * H] + gh[:, H:2 * H])
    n = np.tanh(gi[:, 2 * H:] + r * gh[:, 2 * H:])
    hn = (1 - z) * n + z * hp
    if kill is not None:
        hn[:, kill] = 0
    return hn @ T["head_w"].T + T["head_b"][0]


# ---------------------------------------------------------------- rankers
def rank_scores(T, X, Hp, Hn, L, methods=("random", "magnitude", "activation", "causal_logit", "causal_action",
                                          "taylor"), seed=0):
    H = T["w_hh"].shape[1]
    out = {}
    rng = np.random.default_rng(seed)
    if "random" in methods:
        out["random"] = rng.random(H)
    if "magnitude" in methods:
        out["magnitude"] = (np.linalg.norm(T["head_w"], axis=0) * np.linalg.norm(T["w_hh"], axis=0)
                            + np.linalg.norm(T["head_w"], axis=0))
    if "activation" in methods:
        out["activation"] = Hn.std(0) * np.linalg.norm(T["head_w"], axis=0)
    if "causal_logit" in methods or "causal_action" in methods:
        cl, ca = np.zeros(H), np.zeros(H)
        a0 = L.argmax(-1)
        for j in range(H):
            lj = _one_step(T, X, Hp, kill=[j])
            cl[j] = np.mean((lj - L) ** 2)
            ca[j] = np.mean(lj.argmax(-1) != a0)
        out["causal_logit"], out["causal_action"] = cl, ca
    if "taylor" in methods:
        # first-order estimate of logit change when h_j -> 0: |h_j * d logit / d h_j| through the head
        out["taylor"] = np.mean(np.abs(Hn[:, :, None] * T["head_w"].T[None]), axis=(0, 2))
    return out


def combined(scores, weights=None):
    weights = weights or {"causal_logit": 1.0, "causal_action": 1.0, "activation": 0.5}
    tot = 0
    for k, w in weights.items():
        s = np.asarray(scores[k], float)
        tot = tot + w * (s - s.mean()) / (s.std() + 1e-12)
    return tot


def pruned_teacher(T, keep):
    """Teacher restricted to `keep` units (others removed) WITHOUT retraining."""
    H = T["w_hh"].shape[1]
    keep = np.sort(np.asarray(keep))
    rows = np.concatenate([keep, keep + H, keep + 2 * H])
    return {"w_ih": T["w_ih"][rows], "w_hh": T["w_hh"][rows][:, keep], "b_ih": T["b_ih"][:, rows],
            "b_hh": T["b_hh"][:, rows], "head_w": T["head_w"][:, keep], "head_b": T["head_b"].copy()}


def ridge_init(T, keep, Hp, lam=5e-2):
    """Argon-style reconstruction: keep input rows/head columns, solve recurrent weights so that the kept units'
    gate pre-activations from h[keep] match the teacher's full-state pre-activations (ridge)."""
    H = T["w_hh"].shape[1]
    keep = np.sort(np.asarray(keep))
    K = len(keep)
    rows = np.concatenate([keep, keep + H, keep + 2 * H])
    target = Hp @ T["w_hh"][rows].T + T["b_hh"][:, rows]
    A = np.hstack([Hp[:, keep], np.ones((len(Hp), 1), np.float32)])
    reg = lam * np.eye(K + 1, dtype=np.float32)
    reg[-1, -1] = 0
    sol = np.linalg.solve(A.T @ A + reg, A.T @ target)
    out = pruned_teacher(T, keep)
    out["w_hh"] = sol[:K].T.astype(np.float32)
    out["b_hh"] = sol[K:K + 1].astype(np.float32)
    return out


# ---------------------------------------------------------------- budget search
def size_for(H, fmt="v1", bits=4, bias="f16", bits_map=None):
    rng = np.random.default_rng(0)
    t = {"w_ih": rng.normal(size=(3 * H, 55)), "w_hh": rng.normal(size=(3 * H, H)), "b_ih": rng.normal(size=(1, 3 * H)),
         "b_hh": rng.normal(size=(1, 3 * H)), "head_w": rng.normal(size=(4, H)), "head_b": rng.normal(size=(1, 4))}
    if fmt == "v1":
        return len(pico.write_v1(t, {"kind": "gru", "in_dim": 55, "hidden": H}, bits=bits, bias_dtype=bias,
                                 bits_map=bits_map))
    bm = bits_map or {"w_ih": bits, "w_hh": bits, "head_w": bits, "b_ih": 16, "b_hh": 16, "head_b": 16}
    return len(pico.write_v2(t, H, bm))


def max_hidden(budget, **kw):
    best = None
    for H in range(1, 257):
        if size_for(H, **kw) < budget:
            best = H
    return best


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.compress")
    ap.add_argument("--budget-bytes", type=int, default=None)
    ap.add_argument("--format", default="v1")
    ap.add_argument("--bits", type=int, default=4)
    ap.add_argument("--rank", action="store_true")
    ap.add_argument("--teacher", default=os.path.join(splits.ROOT, "models", "baselines", "pico1_teacher.pico"))
    ap.add_argument("--out", default=os.path.join(splits.ROOT, "evidence", "metrics", "ccfre_rankings.json"))
    a = ap.parse_args(argv)
    if a.budget_bytes:
        res = {}
        for fmt in ("v1", "v2"):
            for bits in ((4, 8) if fmt == "v1" else (2, 3, 4, 8)):
                H = max_hidden(a.budget_bytes, fmt=fmt, bits=bits)
                res[f"{fmt}_i{bits}"] = {"max_hidden": H, "bytes": size_for(H, fmt=fmt, bits=bits) if H else None}
        print(json.dumps({"budget_bytes_strictly_below": a.budget_bytes, "options": res}, indent=1))
    if a.rank:
        _, T = pico.load(a.teacher)
        # Argon's calibration protocol (reproduction reference): teacher rollouts on train seeds 0..1199,
        # 3000 evenly spaced samples, single-unit logit-MSE ablation.
        X, Hp, Hn, L = teacher_rollouts(T, range(0, 1200))
        idx = np.linspace(0, len(X) - 1, 3000, dtype=int)
        sc = rank_scores(T, X[idx], Hp[idx], Hn[idx], L[idx])
        sc["combined"] = combined(sc)
        tops = {k: [int(i) for i in np.argsort(-v)[:24]] for k, v in sc.items()}
        res = {"calibration": "teacher clean rollouts, seeds 0..1199, 3000 evenly spaced steps",
               "reported_reference_top5": [62, 6, 203, 86, 217], "top24": tops,
               "reproduced_top5_causal_logit": tops["causal_logit"][:5],
               "scores": {k: [float(x) for x in v] for k, v in sc.items()}}
        os.makedirs(os.path.dirname(a.out), exist_ok=True)
        json.dump(res, open(a.out, "w"), indent=1)
        print(json.dumps({k: v[:8] for k, v in tops.items()}, indent=1))


if __name__ == "__main__":
    main()
