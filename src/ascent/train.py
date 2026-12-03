"""Recurrent distillation with DAgger, noise-aware targets and quantisation-aware training (PyTorch, CPU).

    python -m ascent.train --config configs/distillation/core.yaml [--seed 0] [--out models/students/x.pico]

Labels come from teachers that observe the CLEAN observation stream (training-time privilege only):
  * `teacher`: frozen PICO-1 GRU-256 (logits for KD + argmax action),
  * `expert` : non-privileged MapperExpert algorithm run on clean observations (action labels).
The student receives the (optionally corrupted) stream, so noise-aware training teaches it to act as the teachers
would on clean input. At inference the student sees only its own observations.
Loss = w_ce * CE(student, label action) + w_kd * T^2 * KL(teacher_T || student_T), masked over valid steps.
QAT: per-row symmetric fake quantisation with straight-through gradients, matching the exporter exactly.
Selection uses the `dev` split only (enforced), on the *exported* quantised file.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import time

import numpy as np
import torch
import yaml

from . import compress, pico, rollout, splits
from .env import GridWorld
from .experts import MapperExpert
from .policy import GRUAgent, _sig

torch.set_num_threads(int(os.environ.get("ASCENT_THREADS", max(1, min(8, os.cpu_count() or 1)))))

DEFAULT = {
    "hidden": 28, "format": "v1", "bits": {"w_ih": 4, "w_hh": 4, "head_w": 4, "b_ih": 16, "b_hh": 16, "head_b": 16},
    "budget_bytes": 5000, "init": "causal_ridge", "init_rank": "causal_logit",
    "label": "expert", "w_ce": 1.0, "w_kd": 0.5, "kd_T": 2.0,
    "rounds": 5, "episodes_per_round": 768, "beta0": 1.0, "beta_decay": 0.5,
    "train_noise": [0.0], "epochs": 12, "lr": 3e-3, "batch": 64, "qat_from_round": 2,
    "dev_n": 256, "dev_noise": 0.05, "dev_metric_weights": {"clean": 1.0, "noise": 0.0},
    "max_dataset_episodes": 6000, "qat": True,
    # ASCENT extensions (all off by default)
    "variant": "default",        # training world (env.VARIANTS or families.FAMILIES)
    "init_from": None,           # start from an existing .pico (continual learning) instead of teacher pruning
    "w_pred": 0.0,               # MPMC: weight of next-observation prediction loss (predictive head)
    "ewc_lambda": 0.0,           # continual learning: EWC penalty strength (diag Fisher on the previous task)
    "ewc_variant": "default",    # previous task for the Fisher estimate
    "replay_frac": 0.0,          # continual learning: fraction of each round's episodes from ewc_variant
    "dev_variants": None,        # list of worlds averaged for dev selection (default: [variant])
}


# ---------------------------------------------------------------- model
def fq(w, bits):
    """fake-quant with STE; bits in {2,3,4,8} quantised rows, 16 = f16, 32 = none."""
    if bits >= 32:
        return w
    if bits == 16:
        return w + (w.half().float() - w).detach()
    qm = (1 << (bits - 1)) - 1
    s = (w.detach().abs().amax(1, keepdim=True) / qm)
    s = torch.where(s == 0, torch.ones_like(s), s).half().float()
    q = torch.clamp(torch.round(w / s), -qm, qm) * s
    return w + (q - w).detach()


class Student(torch.nn.Module):
    def __init__(self, H, in_dim=55, pred=False):
        super().__init__()
        self.H = H
        if pred:  # MPMC predictive head: [h_t, onehot(a_t)] -> logits of the next 50 clean map bits
            self.pred_w = torch.nn.Parameter(torch.randn(50, H + 4) * (1 / np.sqrt(H + 4)))
            self.pred_b = torch.nn.Parameter(torch.zeros(1, 50))
        self.has_pred = pred
        self.w_ih = torch.nn.Parameter(torch.randn(3 * H, in_dim) * (1 / np.sqrt(in_dim)))
        self.w_hh = torch.nn.Parameter(torch.randn(3 * H, H) * (1 / np.sqrt(H)))
        self.b_ih = torch.nn.Parameter(torch.zeros(1, 3 * H))
        self.b_hh = torch.nn.Parameter(torch.zeros(1, 3 * H))
        self.head_w = torch.nn.Parameter(torch.randn(4, H) * (1 / np.sqrt(H)))
        self.head_b = torch.nn.Parameter(torch.zeros(1, 4))
        self.qbits = None

    def load(self, t):
        with torch.no_grad():
            for k in pico.GRU_TENSORS:
                getattr(self, k).copy_(torch.as_tensor(np.asarray(t[k], np.float32).reshape(getattr(self, k).shape)))

    def tensors(self):
        return {k: getattr(self, k).detach().cpu().numpy().astype(np.float32) for k in pico.GRU_TENSORS}

    def w(self, k):
        p = getattr(self, k)
        return fq(p, self.qbits[k]) if self.qbits else p

    def forward(self, X):  # X: (B, T, 55)
        H = self.H
        w_ih, w_hh, b_ih, b_hh = self.w("w_ih"), self.w("w_hh"), self.w("b_ih"), self.w("b_hh")
        hw, hb = self.w("head_w"), self.w("head_b")
        GI = X @ w_ih.T + b_ih
        h = X.new_zeros(X.shape[0], H)
        outs = []
        for t in range(X.shape[1]):
            gh = h @ w_hh.T + b_hh
            gi = GI[:, t]
            r = torch.sigmoid(gi[:, :H] + gh[:, :H])
            z = torch.sigmoid(gi[:, H:2 * H] + gh[:, H:2 * H])
            n = torch.tanh(gi[:, 2 * H:] + r * gh[:, 2 * H:])
            h = (1 - z) * n + z * h
            outs.append(h)
        Hs = torch.stack(outs, 1)
        self.last_hidden = Hs
        return Hs @ hw.T + hb

    def predict(self, Ax):  # Ax: (B, T) executed actions
        pw = fq(self.pred_w, 4) if self.qbits else self.pred_w
        pb = fq(self.pred_b, 16) if self.qbits else self.pred_b
        oh = torch.nn.functional.one_hot(Ax.clamp(min=0), 4).float()
        return torch.cat([self.last_hidden, oh], -1) @ pw.T + pb

    def pred_tensors(self):
        """INT4 per-row quantised MPMC head (dequantised values) + packed size in bytes."""
        w = fq(self.pred_w.detach(), 4).numpy().astype(np.float32)
        b = self.pred_b.detach().half().float().numpy().astype(np.float32)
        nbytes = (w.size + 1) // 2 + 2 * w.shape[0] + 2 * b.size
        return {"pred_w": w, "pred_b": b}, nbytes


# ---------------------------------------------------------------- data collection
def collect(seeds, teacher_T, student_T, beta, label, noise_levels, rng, variant="default"):
    """beta: probability that the executed action is the label policy's action (else the student's)."""
    envs = rollout.make_envs(seeds, variant)
    B, Tm = len(envs), max(e.max_steps for e in envs)
    Xs = np.zeros((B, Tm, 55), np.uint8)
    Lt = np.zeros((B, Tm, 4), np.float16)
    Ae = np.zeros((B, Tm), np.int8)
    M = np.zeros((B, Tm), bool)
    Ax = np.zeros((B, Tm), np.int8)
    Cm = np.zeros((B, Tm, 50), np.uint8)
    p_ep = rng.choice(noise_levels, B)
    experts = [MapperExpert(seed=int(s)) for s in seeds]
    Ht = teacher_T["w_hh"].shape[1]
    ht = np.zeros((B, Ht), np.float32)
    stu = GRUAgent(student_T) if student_T is not None else None
    if stu:
        stu.reset(B)
    for t in range(Tm):
        alive = [i for i, e in enumerate(envs) if not e.done]
        if not alive:
            break
        clean = np.stack([e.obs() for e in envs])
        noisy = clean.copy()
        flips = rng.random((B, 50)) < p_ep[:, None]
        noisy[:, :50] = np.where(flips, 1 - clean[:, :50], clean[:, :50])
        # teacher on clean stream
        T = teacher_T
        gi = clean @ T["w_ih"].T + T["b_ih"][0]
        gh = ht @ T["w_hh"].T + T["b_hh"][0]
        r = _sig(gi[:, :Ht] + gh[:, :Ht]); z = _sig(gi[:, Ht:2 * Ht] + gh[:, Ht:2 * Ht])
        n = np.tanh(gi[:, 2 * Ht:] + r * gh[:, 2 * Ht:])
        ht = ((1 - z) * n + z * ht).astype(np.float32)
        lt = ht @ T["head_w"].T + T["head_b"][0]
        sa = stu.step(noisy) if stu else None
        for i in alive:
            experts[i].observe(clean[i])
            ea = experts[i].act()
            lab = ea if label == "expert" else int(lt[i].argmax())
            Xs[i, t], Lt[i, t], Ae[i, t], M[i, t] = noisy[i], lt[i], lab, True
            Cm[i, t] = clean[i, :50]
            a = lab if (stu is None or rng.random() < beta) else int(sa[i])
            Ax[i, t] = a
            experts[i].commit(a)
            envs[i].step(a)
    return {"X": Xs, "L": Lt, "A": Ae, "M": M, "Ax": Ax, "C": Cm}


def cat(ds):
    return {k: np.concatenate([d[k] for d in ds]) for k in ds[0]}


# ---------------------------------------------------------------- training
def fisher_diag(model, data, n_batches=40, batch=64, rng=None):
    """Empirical diagonal Fisher of the label cross-entropy on previous-task data (EWC)."""
    rng = rng or np.random.default_rng(0)
    F = {k: torch.zeros_like(p) for k, p in model.named_parameters() if not k.startswith("pred")}
    N = len(data["X"])
    for _ in range(n_batches):
        idx = torch.as_tensor(rng.choice(N, min(batch, N), replace=False))
        m = torch.as_tensor(data["M"])[idx]
        tl = int(m.any(0).nonzero().max()) + 1
        x = torch.as_tensor(data["X"][idx.numpy(), :tl], dtype=torch.float32)
        a = torch.as_tensor(data["A"][idx.numpy(), :tl].astype(np.int64))
        mf = m[:, :tl].float()
        out = model(x)
        ce = (torch.nn.functional.cross_entropy(out.reshape(-1, 4), a.reshape(-1), reduction="none")
              .reshape(mf.shape) * mf).sum() / mf.sum().clamp(min=1)
        model.zero_grad()
        ce.backward()
        for k, p in model.named_parameters():
            if k in F and p.grad is not None:
                F[k] += p.grad.detach() ** 2 / n_batches
    model.zero_grad()
    return F


def train_epochs(model, data, cfg, epochs, rng, log, ewc=None):
    opt = torch.optim.Adam(model.parameters(), lr=cfg["lr"])
    N = len(data["X"])
    X = torch.as_tensor(data["X"], dtype=torch.float32)
    L = torch.as_tensor(data["L"].astype(np.float32))
    A = torch.as_tensor(data["A"].astype(np.int64))
    M = torch.as_tensor(data["M"])
    Tk = cfg["kd_T"]
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=max(1, epochs * ((N + cfg["batch"] - 1) // cfg["batch"])),
                                                       eta_min=cfg["lr"] * 0.1)
    for ep in range(epochs):
        perm = rng.permutation(N)
        tot, cnt = 0.0, 0
        for i in range(0, N, cfg["batch"]):
            idx = torch.as_tensor(perm[i:i + cfg["batch"]])
            m = M[idx]
            tl = int(m.any(0).nonzero().max()) + 1
            x, l, a, m = X[idx, :tl], L[idx, :tl], A[idx, :tl], m[:, :tl]
            out = model(x)
            mf = m.float()
            nv = mf.sum().clamp(min=1)
            ce = (torch.nn.functional.cross_entropy(out.reshape(-1, 4), a.reshape(-1), reduction="none")
                  .reshape(m.shape) * mf).sum() / nv
            loss = cfg["w_ce"] * ce
            if cfg["w_kd"] > 0:
                pt = torch.softmax(l / Tk, -1)
                ls = torch.log_softmax(out / Tk, -1)
                kd = ((pt * (torch.log(pt + 1e-9) - ls)).sum(-1) * mf).sum() / nv * Tk * Tk
                loss = loss + cfg["w_kd"] * kd
            if cfg.get("w_pred", 0) > 0 and getattr(model, "has_pred", False) and tl > 1:
                ax = torch.as_tensor(data["Ax"][idx.numpy(), :tl].astype(np.int64))
                tgt = torch.as_tensor(data["C"][idx.numpy(), 1:tl].astype(np.float32))
                pm = (m[:, :tl - 1] & m[:, 1:tl]).float()
                pl = model.predict(ax)[:, :tl - 1]
                bce = torch.nn.functional.binary_cross_entropy_with_logits(pl, tgt, reduction="none").mean(-1)
                loss = loss + cfg["w_pred"] * (bce * pm).sum() / pm.sum().clamp(min=1)
            if ewc is not None:
                F, theta0, lam = ewc
                pen = sum((F[k] * (p - theta0[k]) ** 2).sum() for k, p in model.named_parameters() if k in F)
                loss = loss + lam * pen
            opt.zero_grad()
            loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            tot += loss.item() * len(idx)
            cnt += len(idx)
        log(f"    epoch {ep:2d} loss {tot / max(cnt, 1):.4f}")


def export(model, cfg, meta=None):
    t = model.tensors()
    H = model.H
    if cfg["format"] == "v1":
        bm = {k: ("f16" if v == 16 else "f32" if v == 32 else v) for k, v in cfg["bits"].items()}
        data = pico.write_v1(t, {"kind": "gru", "in_dim": 55, "hidden": H}, bits_map=bm, meta=meta or {})
    else:
        data = pico.write_v2(t, H, cfg["bits"])
    return data


def evaluate_bytes(data, seeds, noise, variants=("default",)):
    hdr, t = pico.parse(data)
    ag = GRUAgent(t)
    c = np.mean([rollout.run(ag, seeds, variant=v)["success"].mean() for v in variants])
    nz = np.mean([rollout.run(ag, seeds, variant=v, noise=noise)["success"].mean() for v in variants]) if noise > 0 else c
    return float(c), float(nz)


def run_training(cfg, seed=0, out=None, log=print):
    cfg = {**DEFAULT, **cfg}
    rng = np.random.default_rng(seed)
    torch.manual_seed(seed)
    _, teacher = pico.load(os.path.join(splits.ROOT, "models", "baselines", "pico1_teacher.pico"))
    H = cfg["hidden"]
    model = Student(H, pred=cfg["w_pred"] > 0)
    t0 = time.time()
    seed_base = splits.SPLITS["train"][0] + 100_000 * (seed % 8)
    next_seed = seed_base
    # initialisation
    ewc = None
    if cfg["init_from"]:
        p0 = cfg["init_from"] if os.path.isabs(cfg["init_from"]) else os.path.join(splits.ROOT, cfg["init_from"])
        _, t_init = pico.load(p0)
        if int(t_init["w_hh"].shape[1]) != H:
            raise ValueError("init_from hidden size differs from cfg.hidden")
        model.load(t_init)
        log(f"  init_from {cfg['init_from']}")
        if cfg["ewc_lambda"] > 0:
            prev = list(range(next_seed, next_seed + 256))
            splits.assert_selection_ok(prev, "EWC Fisher")
            next_seed += 256
            dprev = collect(prev, teacher, t_init, 0.0, cfg["label"], [0.0], rng, cfg["ewc_variant"])
            F = fisher_diag(model, dprev, rng=rng)
            theta0 = {k: p.detach().clone() for k, p in model.named_parameters()}
            ewc = (F, theta0, cfg["ewc_lambda"])
            log(f"  EWC fisher mean {np.mean([float(v.mean()) for v in F.values()]):.3e}")
    elif cfg["init"] in ("causal_ridge", "magnitude_ridge", "random_ridge", "activation_ridge", "combined_ridge",
                       "causal_action_ridge"):
        cal = list(range(next_seed, next_seed + 600))
        splits.assert_selection_ok(cal, "pruning calibration")
        next_seed += 600
        X, Hp, Hn, L = compress.teacher_rollouts(teacher, cal)
        method = cfg["init"].replace("_ridge", "")
        method = {"causal": "causal_logit"}.get(method, method)
        idx = rng.choice(len(X), min(3000, len(X)), replace=False)
        sc = compress.rank_scores(teacher, X[idx], Hp[idx], Hn[idx], L[idx],
                                  methods=(method,) if method != "combined" else
                                  ("causal_logit", "causal_action", "activation"), seed=seed)
        s = compress.combined(sc) if method == "combined" else sc[method]
        keep = np.argsort(-s)[:H]
        model.load(compress.ridge_init(teacher, keep, Hp))
        log(f"  init {cfg['init']} units {sorted(int(k) for k in keep)[:8]}...")
    dev = list(splits.seeds("dev", cfg["dev_n"]))
    splits.assert_selection_ok(dev)
    data = []
    history = []
    best = (-1, None, None, None)
    student_T = None
    beta = cfg["beta0"]
    for rd in range(cfg["rounds"]):
        n = cfg["episodes_per_round"]
        seeds_r = list(range(next_seed, next_seed + n))
        next_seed += n
        splits.assert_selection_ok(seeds_r, "training")
        st = student_T if rd > 0 else (pico.parse(export(model, cfg))[1] if cfg["init_from"] else None)
        n_rep = int(round(cfg["replay_frac"] * n))
        d = collect(seeds_r[n_rep:], teacher, st, beta, cfg["label"], cfg["train_noise"], rng, cfg["variant"])
        if n_rep:
            d = cat([d, collect(seeds_r[:n_rep], teacher, st, beta, cfg["label"], cfg["train_noise"], rng,
                                cfg["ewc_variant"])])
        data.append(d)
        D = cat(data)
        if len(D["X"]) > cfg["max_dataset_episodes"]:
            keep_i = rng.choice(len(D["X"]), cfg["max_dataset_episodes"], replace=False)
            D = {k: v[keep_i] for k, v in D.items()}
        if cfg["qat"] and rd >= cfg["qat_from_round"]:
            model.qbits = cfg["bits"]
        log(f"  round {rd} beta={beta:.2f} episodes={len(D['X'])} qat={model.qbits is not None} t={time.time() - t0:.0f}s")
        train_epochs(model, D, cfg, cfg["epochs"], rng, lambda m: None, ewc=ewc)
        blob = export(model, cfg)
        c, nz = evaluate_bytes(blob, dev, cfg["dev_noise"], cfg["dev_variants"] or [cfg["variant"]])
        w = cfg["dev_metric_weights"]
        score = w["clean"] * c + w["noise"] * nz
        history.append({"round": rd, "dev_clean": c, "dev_noise": nz, "score": score, "bytes": len(blob),
                        "qat": model.qbits is not None, "t": time.time() - t0})
        log(f"  round {rd}: dev clean {c:.3f} noise{cfg['dev_noise']} {nz:.3f} bytes {len(blob)}")
        if (model.qbits is not None or not cfg["qat"]) and score > best[0]:
            best = (score, blob, rd, model.pred_tensors() if model.has_pred else None)
        student_T = pico.parse(blob)[1]
        beta *= cfg["beta_decay"]
    blob = best[1]
    if blob is None:
        raise RuntimeError("no QAT round completed")
    if len(blob) >= cfg["budget_bytes"]:
        raise RuntimeError(f"exported {len(blob)} B >= budget {cfg['budget_bytes']} B")
    info = {"bytes": len(blob), "sha256": hashlib.sha256(blob).hexdigest(), "best_round": best[2],
            "history": history, "config": cfg, "train_seed": seed, "wall_s": time.time() - t0,
            "params": int(sum(np.asarray(v).size for v in pico.parse(blob)[1].values()))}
    if out:
        os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
        open(out, "wb").write(blob)
        if best[3] is not None:
            np.savez(out + ".mpmc.npz", **best[3][0])
            info["mpmc_bytes_int4"] = best[3][1]
        json.dump(info, open(out + ".json", "w"), indent=1, default=str)
    return blob, info


def config_hash(cfg):
    return hashlib.sha256(json.dumps(cfg, sort_keys=True, default=str).encode()).hexdigest()[:12]


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.train")
    ap.add_argument("--config", required=True)
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--out", default=None)
    ap.add_argument("--set", nargs="*", default=[], help="override key=yaml_value")
    a = ap.parse_args(argv)
    cfg = yaml.safe_load(open(a.config)) or {}
    for kv in a.set:
        k, v = kv.split("=", 1)
        cfg[k] = yaml.safe_load(v)
    name = os.path.splitext(os.path.basename(a.config))[0]
    out = a.out or os.path.join(splits.ROOT, "models", "students", f"{name}_s{a.seed}.pico")
    blob, info = run_training(cfg, a.seed, out)
    print(json.dumps({k: info[k] for k in ("bytes", "sha256", "best_round", "wall_s", "params")}, indent=1))
    print(json.dumps(info["history"], indent=1))


if __name__ == "__main__":
    main()
