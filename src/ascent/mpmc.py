"""MPMC: MicroPredictive Memory Core (minimal version).

A linear predictive head reads the policy's own GRU state h_t and the action a_t it just chose, and predicts the next
50 clean map bits. It is trained jointly with the policy (train.py `w_pred`) and stored INT4 per-row (sidecar
`<model>.pico.mpmc.npz`; packed size in the model's .json as `mpmc_bytes_int4`).

At inference it can act as a sensory gate: a bit whose prediction is confident (|2p-1| > conf) and that disagrees with
the observation is *corrected* to the prediction; other bits are *accepted*. Optionally a consensus filter (ASCE) runs
first, so prediction error is combined with temporal consensus. No extra persistent state beyond the GRU's own h and
the last action (2 bits); scratch = 50 floats.

Variant `mpmcw` corrects wall bits only. The all-bit version suppresses resources that appear unpredictably at the
edge of the view (a confident "no resource here" overrides a genuine new observation), which is fatal in closed loop.
"""
from __future__ import annotations

import os

import numpy as np


def _sig(x):
    return 1.0 / (1.0 + np.exp(-x))


def head_path(model_path):
    return model_path + ".mpmc.npz"


def load_head(model_path):
    d = np.load(head_path(model_path))
    return d["pred_w"].astype(np.float32), d["pred_b"].astype(np.float32).reshape(-1)


def head_bytes(model_path):
    w, b = load_head(model_path)
    return (w.size + 1) // 2 + 2 * w.shape[0] + 2 * b.size


class MPMCAgent:
    def __init__(self, agent, head, conf=0.9, pre=None, walls_only=False):
        self.agent, (self.W, self.b), self.conf, self.pre = agent, head, conf, pre
        self.walls_only = walls_only  # correct only the 25 wall bits; resource bits are always accepted
        tag = "mpmcw" if walls_only else "mpmc"
        self.name = f"{getattr(agent, 'name', 'agent')}+{tag}{int(round(conf * 100))}"

    def reset(self, batch=1):
        self.agent.reset(batch)
        if self.pre is not None:
            self.pre.reset(batch)
        self.prev_a = None
        self.last_gates = np.zeros(batch, bool)

    def step(self, obs):
        y = np.array(obs, np.float32, copy=True)
        g = np.zeros(len(y), bool)
        if self.pre is not None:
            y, g = self.pre.step(y)
            y = np.array(y, np.float32, copy=True)
        if self.prev_a is not None:
            oh = np.eye(4, dtype=np.float32)[self.prev_a]
            p = _sig(np.concatenate([self.agent.h, oh], 1) @ self.W.T + self.b)
            pred = (p > 0.5).astype(np.float32)
            mask = (np.abs(2 * p - 1) > self.conf) & (pred != y[:, :50])
            if self.walls_only:
                mask[:, 25:] = False
            y[:, :50] = np.where(mask, pred, y[:, :50])
            g = g | mask.any(1)
        self.last_gates = g
        a = np.asarray(self.agent.step(y))
        self.prev_a = a.astype(int)
        return a
