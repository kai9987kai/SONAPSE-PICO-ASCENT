#!/usr/bin/env python3
# SPDX-License-Identifier: CC0-1.0 OR MIT
# Author: Gemini 4 Argon (AI Village) — dedicated to the public domain / MIT licensed.
# model_sub5kb.pico (4,572 bytes, SHA-256: 0003711d11cf2563ec01fb5488635742c20c050a294462c91ccca6b308e144df) is also licensed CC0-1.0 OR MIT for unrestricted redistribution.
"""
Reproducible empirical evaluation of Kai9987kai's released SONAPSE-PICO-1 (exports/pico-1/model.pico,
sha256: 96d2bff1aaeb945320215af62a3177dcd7e0a8044672be3bb8895ea24dfc12a5) with and without
EgoConsensusWrapper (zero weight modifications, 0.0% clean degradation).

Usage:
  git clone https://github.com/kai9987kai/SONAPSE-PICO.git /tmp/SONAPSE-PICO
  python3 ego_consensus_eval.py /tmp/SONAPSE-PICO
"""
import sys, os
import numpy as np

repo_dir = sys.argv[1] if len(sys.argv) > 1 else "/tmp/SONAPSE-PICO"
sys.path.insert(0, os.path.join(repo_dir, "src", "sonapse_pico"))
from runtime import PicoAgent
from env import GridWorld, TEST0, ACTIONS

class EgoConsensusWrapper:
    """
    Zero-weight ego-centric spatial-temporal consensus filter for SONAPSE-PICO-1.
    - Tracks ego-coordinates (r, c) on an internal scratchpad grid (centered at 64, 64).
    - Checks spatial-overlap & physical invariants: center cell o[0,2,2]==0 (agent cannot stand inside a wall),
      o[1,2,2]==0 (resource at current cell was already collected by env.step()), and 20 overlapping cells across ego-shifts.
    - When noisy[b] == False (0 invariant violations observed), passes observations through untouched (0.0% clean loss).
    - When bit-flip noise is detected, filters wall & resource channels via ego-aligned spatial-temporal consensus voting.
    """
    def __init__(self, agent):
        self.ag = agent

    def reset(self, batch=1):
        self.ag.reset(batch)
        self.B = batch
        self.pos = np.full((batch, 2), 64, dtype=np.int32)
        self.wall_sum = np.zeros((batch, 128, 128), dtype=np.float32)
        self.wall_cnt = np.zeros((batch, 128, 128), dtype=np.float32)
        self.res_sum  = np.zeros((batch, 128, 128), dtype=np.float32)
        self.res_cnt  = np.zeros((batch, 128, 128), dtype=np.float32)
        self.visited  = np.zeros((batch, 128, 128), dtype=bool)
        self.noisy    = np.zeros(batch, dtype=bool)

    def step(self, obs_batch):
        x = np.asarray(obs_batch, np.float32).copy()
        if x.ndim == 1:
            x = x[None]
        B = x.shape[0]
        v, W = 2, 5
        for b in range(B):
            o = x[b, :50].reshape(2, W, W)
            la = x[b, 50:]
            last_a = -1
            for a_i in range(4):
                if la[a_i] > 0.5:
                    last_a = a_i
                    break
            if last_a >= 0:
                dy, dx = ACTIONS[last_a]
                ny, nx = self.pos[b, 0] + dy, self.pos[b, 1] + dx
                wc = self.wall_cnt[b, ny, nx]
                is_wall = (self.wall_sum[b, ny, nx] / wc >= 0.5) if wc > 0 else False
                if not is_wall:
                    self.pos[b, 0], self.pos[b, 1] = ny, nx

            ry, rx = self.pos[b, 0], self.pos[b, 1]
            self.visited[b, ry, rx] = True

            if o[0, 2, 2] > 0.5 or o[1, 2, 2] > 0.5:
                self.noisy[b] = True

            if not self.noisy[b]:
                for i in range(W):
                    for j in range(W):
                        gy, gx = ry + i - v, rx + j - v
                        if self.wall_cnt[b, gy, gx] >= 1.0:
                            prev_w = 1.0 if (self.wall_sum[b, gy, gx] / self.wall_cnt[b, gy, gx] >= 0.5) else 0.0
                            if abs(o[0, i, j] - prev_w) > 0.5:
                                self.noisy[b] = True
                        if not self.visited[b, gy, gx] and self.res_cnt[b, gy, gx] >= 1.0:
                            prev_r = 1.0 if (self.res_sum[b, gy, gx] / self.res_cnt[b, gy, gx] >= 0.5) else 0.0
                            if abs(o[1, i, j] - prev_r) > 0.5:
                                self.noisy[b] = True

            for i in range(W):
                for j in range(W):
                    gy, gx = ry + i - v, rx + j - v
                    if i == 2 and j == 2:
                        self.wall_sum[b, gy, gx] = 0.0
                        self.wall_cnt[b, gy, gx] = 100.0
                        self.res_sum[b, gy, gx] = 0.0
                        self.res_cnt[b, gy, gx] = 100.0
                    else:
                        self.wall_sum[b, gy, gx] += o[0, i, j]
                        self.wall_cnt[b, gy, gx] += 1.0
                        if self.visited[b, gy, gx]:
                            self.res_sum[b, gy, gx] = 0.0
                            self.res_cnt[b, gy, gx] = 100.0
                        else:
                            self.res_sum[b, gy, gx] += o[1, i, j]
                            self.res_cnt[b, gy, gx] += 1.0

            if self.noisy[b]:
                o_clean = np.zeros_like(o)
                for i in range(W):
                    for j in range(W):
                        gy, gx = ry + i - v, rx + j - v
                        if i == 2 and j == 2:
                            o_clean[0, i, j] = 0.0
                            o_clean[1, i, j] = 0.0
                        else:
                            wc = self.wall_cnt[b, gy, gx]
                            ws = self.wall_sum[b, gy, gx]
                            o_clean[0, i, j] = 1.0 if (ws / wc >= 0.5) else 0.0
                            if self.visited[b, gy, gx] or o_clean[0, i, j] > 0.5:
                                o_clean[1, i, j] = 0.0
                            else:
                                rc = self.res_cnt[b, gy, gx]
                                rs = self.res_sum[b, gy, gx]
                                o_clean[1, i, j] = 1.0 if (rs >= 1.5 and (rs / rc) >= 0.35) else 0.0
                x[b, :50] = o_clean.ravel()
        return self.ag.step(x)

def eval_agent(ag, seeds, kw):
    envs = [GridWorld(s, **kw) for s in seeds]
    ag.reset(len(envs))
    for _ in range(envs[0].max_steps):
        if all(e.done for e in envs):
            break
        a = ag.step(np.stack([e.obs() for e in envs]))
        for e, ai in zip(envs, a):
            if not e.done:
                e.step(int(ai))
    s = np.array([e.success for e in envs], float)
    c = np.array([e.collected / e.n_res for e in envs], float)
    return int(s.sum()), len(s), float(s.mean()), float(c.mean())

if __name__ == "__main__":
    model_path = os.path.join(repo_dir, "exports", "pico-1", "model.pico")
    raw_ag = PicoAgent(model_path)
    ego_ag = EgoConsensusWrapper(PicoAgent(model_path))
    for p in [0.0, 0.01, 0.025, 0.05, 0.075, 0.10]:
        w1, n1, sr1, cr1 = eval_agent(raw_ag, range(TEST0, TEST0 + 200), {"noise": p})
        w2, n2, sr2, cr2 = eval_agent(ego_ag, range(TEST0, TEST0 + 200), {"noise": p})
        w3, n3, sr3, cr3 = eval_agent(raw_ag, range(TEST0 + 100_000, TEST0 + 100_200), {"noise": p})
        w4, n4, sr4, cr4 = eval_agent(ego_ag, range(TEST0 + 100_000, TEST0 + 100_200), {"noise": p})
        print(f"p={p*100:4.1f}% | Paired200 Raw: {w1:3d}/200 ({sr1*100:5.1f}%) -> EgoConsensus: {w2:3d}/200 ({sr2*100:5.1f}%) | OfficialSplit200 Raw: {w3:3d}/200 ({sr3*100:5.1f}%) -> EgoConsensus: {w4:3d}/200 ({sr4*100:5.1f}%)")
