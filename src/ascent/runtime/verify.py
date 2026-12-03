"""Closed-loop Python/NumPy vs C99 parity.

    python -m ascent.runtime.verify [--models ...] [--episodes 64] [--noise 0.05]

For every step the SAME raw observation is fed to the NumPy reference (policy + filter) and to the C CLI.
The environment advances with the reference action. Reported separately (never conflated):
  observation parity (filtered 50 map bits), gate parity, action parity, max |logit diff|, max |hidden diff|,
  whole-episode action-trace parity.
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess

import numpy as np

from .. import pico, splits
from ..env import GridWorld
from ..filters import CompactGate, OriginalGate
from ..policy import GRUAgent
from .build import COMPACT, build, exe_name


class CAgent:
    def __init__(self, exe, model, packed=True, filt="none"):
        args = [exe, "run", model, "--filter", filt, "--dump"] + (["--packed"] if packed else [])
        self.p = subprocess.Popen(args, stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)

    def reset(self):
        self.p.stdin.write("R\n")

    def step(self, x):
        self.p.stdin.write("O " + " ".join("1" if v > 0.5 else "0" for v in x) + "\n")
        self.p.stdin.flush()
        line = self.p.stdout.readline().strip()
        if line.startswith("E"):
            raise RuntimeError(line)
        head, bits, hid = line.split("|")
        f = head.split()
        return int(f[0]), int(f[1]), np.array(f[2:], np.float64), bits.strip(), np.array(hid.split(), np.float64)

    def close(self):
        try:
            self.p.stdin.write("Q\n")
            self.p.stdin.flush()
        except OSError:
            pass
        self.p.wait(timeout=10)


def verify(model, exe, filt_py, filt_c, seeds, noise, packed=True, variant="default"):
    _, T = pico.load(model)
    ref = GRUAgent(T)
    c = CAgent(exe, model, packed, filt_c)
    st = {"steps": 0, "action_eq": 0, "gate_eq": 0, "obs_eq": 0, "max_logit_diff": 0.0, "max_hidden_diff": 0.0,
          "episodes": 0, "trace_eq": 0, "mean_logit_diff": 0.0}
    sum_ld = 0.0
    for s in seeds:
        if variant == "default":
            env = GridWorld(int(s), noise=noise)
        else:  # v0.3: other worlds (e.g. big15/big17 long-horizon parity); default path unchanged
            from ..rollout import make_envs
            env = make_envs([int(s)], variant, noise)[0]
        ref.reset(1)
        if filt_py is not None:
            filt_py.reset(1)
        c.reset()
        same_trace = True
        while not env.done:
            x = env.obs()
            if filt_py is not None:
                y, g = filt_py.step(x[None])
                y, g = y[0], bool(g[0])
            else:
                y, g = x, False
            a = int(ref.step(y[None])[0])
            ca, cg, cl, cbits, ch = c.step(x)
            pbits = "".join("1" if v > 0.5 else "0" for v in y[:50])
            st["steps"] += 1
            st["action_eq"] += ca == a
            st["gate_eq"] += cg == int(g)
            st["obs_eq"] += cbits == pbits
            ld = float(np.abs(cl - ref.logits[0]).max())
            sum_ld += ld
            st["max_logit_diff"] = max(st["max_logit_diff"], ld)
            st["max_hidden_diff"] = max(st["max_hidden_diff"], float(np.abs(ch - ref.h[0]).max()))
            same_trace &= ca == a
            env.step(a)
        st["episodes"] += 1
        st["trace_eq"] += same_trace
    c.close()
    st["mean_logit_diff"] = sum_ld / max(st["steps"], 1)
    return st


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.runtime.verify")
    ap.add_argument("--models", nargs="*", default=None)
    ap.add_argument("--episodes", type=int, default=64)
    ap.add_argument("--noise", type=float, nargs="*", default=[0.0, 0.05])
    ap.add_argument("--out", default=os.path.join(splits.ROOT, "evidence", "metrics", "runtime_parity.json"))
    a = ap.parse_args(argv)
    models = a.models or [os.path.join(splits.ROOT, "models", "baselines", "pico1_teacher.pico"),
                          os.path.join(splits.ROOT, "models", "baselines", "pico_student_sub5kb.pico")]
    fin = os.path.join(splits.ROOT, "models", "finalists")
    if a.models is None and os.path.isdir(fin):
        models += [os.path.join(fin, f) for f in sorted(os.listdir(fin)) if f.endswith(".pico")]
    exes = {}
    results = []
    seeds = list(splits.seeds("dev", a.episodes))
    for model in models:
        for ftag in ("none", "orig", "c548", "c292", "c100"):
            tag = ftag if ftag in COMPACT else "c548"
            if tag not in exes:
                exes[tag] = exe_name(tag) if os.path.exists(exe_name(tag)) else build(tag)[0]
            if ftag == "none":
                fp, fc = None, "none"
            elif ftag == "orig":
                fp, fc = OriginalGate(), "orig"
            else:
                fp, fc = CompactGate(*COMPACT[ftag], name=ftag), "compact"
            for nz in a.noise:
                for packed in (True, False):
                    if os.path.basename(model).startswith("pico1_teacher") and ftag not in ("none", "orig"):
                        continue
                    r = verify(model, exes[tag], fp, fc, seeds, nz, packed)
                    r.update({"model": os.path.relpath(model, splits.ROOT), "filter": ftag, "noise": nz,
                              "c_mode": "packed" if packed else "fp32", "seeds": f"dev[{seeds[0]}..{seeds[-1]}]"})
                    results.append(r)
                    print(json.dumps(r))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(results, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
