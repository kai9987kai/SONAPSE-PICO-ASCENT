"""Export Python reference traces + layouts for the JS parity test and the web lab."""
import json, os, sys
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from ascent import splits, pico
from ascent.env import GridWorld
from ascent.filters import make_filter
from ascent.policy import GRUAgent


def layout(seed, **kw):
    e = GridWorld(seed, **kw)
    return {"seed": seed, "size": e.size, "walls": e.walls.astype(int).tolist(), "start": list(e.start),
            "res": [list(r) for r in sorted(e.res0)], "max_steps": e.max_steps}


def traces(model_path, filt, seeds, noise):
    _, T = pico.load(model_path)
    ag = GRUAgent(T)
    eps = []
    for s in seeds:
        env = GridWorld(s, noise=noise)
        f = make_filter(filt)
        ag.reset(1)
        if f: f.reset(1)
        rec = {"layout": str(s), "obs": [], "actions": [], "gates": [], "fbits": [], "logits": []}
        while not env.done:
            x = env.obs()
            y, g = (f.step(x[None]) if f else (x[None], np.array([False])))
            a = int(ag.step(y)[0])
            rec["obs"].append([int(v) for v in x]); rec["actions"].append(a); rec["gates"].append(bool(g[0]))
            rec["fbits"].append("".join("1" if v > 0.5 else "0" for v in y[0, :50]))
            rec["logits"].append([float(v) for v in ag.logits[0]])
            env.step(a)
        rec["final_pos"] = [int(v) for v in env.pos]; rec["collected"] = env.collected
        eps.append(rec)
    return eps


if __name__ == "__main__":
    out = sys.argv[1]
    models = sys.argv[2:]
    seeds = list(splits.seeds("dev", 24))
    fx = {"layouts": {str(s): layout(s) for s in seeds}, "models": []}
    for m in models:
        for filt, nz in (("none", 0.0), ("none", 0.05), ("asce_original", 0.05), ("asce_c548", 0.05)):
            fx["models"].append({"name": os.path.basename(m), "path": os.path.abspath(m), "sha256": pico.sha256_file(m),
                                 "filter": filt, "noise": nz, "episodes": traces(m, filt, seeds, nz)})
    json.dump(fx, open(out, "w"))
