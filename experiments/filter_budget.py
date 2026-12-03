"""ASCE filter budget study (Objective D) on the validation split.
Bit-level diagnostics use the simulator's clean map as ground truth for MEASUREMENT ONLY (never given to agents):
  corrupted bit restored        -> true correction
  clean bit changed by filter   -> false-positive correction
  corrupted bit left as is      -> missed corruption (false negative)
Run: python experiments/filter_budget.py [n]"""
import json, os, sys, time
import numpy as np
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))
from ascent import agents as A, splits, stats
from ascent.env import GridWorld, VARIANTS
from ascent.filters import make_filter, COMPACT_PRESETS

def run(policy_spec, filt_name, seeds, noise, variant):
    pol = A.make(policy_spec)
    envs = [GridWorld(int(s), noise=noise, **VARIANTS[variant]) for s in seeds]
    B = len(envs); pol.reset(B)
    f = make_filter(filt_name)
    if f: f.reset(B)
    tp = fp = fn = clean_bits = corrupt_bits = 0
    gate = np.zeros(B, bool)
    for _ in range(max(e.max_steps for e in envs)):
        alive = [i for i, e in enumerate(envs) if not e.done]
        if not alive: break
        clean = np.stack([e.clean_map().ravel() for e in envs])
        obs = np.stack([e.obs() for e in envs])
        if f:
            y, g = f.step(obs)
            gate[alive] |= g[alive]
        else:
            y = obs
        a = pol.step(y)
        for i in alive:
            c, o, z = clean[i] > .5, obs[i, :50] > .5, y[i, :50] > .5
            bad = c != o
            tp += int((bad & (z == c)).sum()); fn += int((bad & (z != c)).sum())
            fp += int((~bad & (z != c)).sum())
            corrupt_bits += int(bad.sum()); clean_bits += int((~bad).sum())
            envs[i].step(int(a[i]))
    s = np.array([e.success for e in envs])
    return {"policy": policy_spec, "filter": filt_name or "none", "noise": noise, "variant": variant,
            "wins": int(s.sum()), "n": B, "success": float(s.mean()), "gate_episodes": int(gate.sum()),
            "true_corrections": tp, "missed_corruptions": fn, "false_positive_changes": fp,
            "corrupt_bits": corrupt_bits, "clean_bits": clean_bits,
            "fp_rate": fp / max(clean_bits, 1), "recall": tp / max(corrupt_bits, 1),
            "filter_state_bytes": make_filter(filt_name).state_bytes if filt_name else 0,
            "per_episode_success": s.astype(int).tolist()}

if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 256
    seeds = list(splits.seeds("validation", n)); splits.assert_selection_ok(seeds)
    filters = [None, "asce_original"] + list(COMPACT_PRESETS)
    out = []
    for pol in ("teacher", "student"):
        for variant, noise in (("default", 0.0), ("default", 0.025), ("default", 0.05), ("default", 0.10),
                               ("dynamic", 0.0), ("dynamic", 0.05)):
            for f in filters:
                t0 = time.time(); r = run(pol, f, seeds, noise, variant); out.append(r)
                print(f"{pol:8s} {variant:8s} {noise:<5} {r['filter']:14s} {r['wins']:3d}/{n} gate {r['gate_episodes']:3d} "
                      f"recall {r['recall']:.3f} fp {r['fp_rate']:.4f} ({time.time()-t0:.0f}s)", flush=True)
    json.dump({"split": "validation", "seeds": [seeds[0], seeds[-1]], "results": out},
              open(os.path.join(splits.ROOT, "evidence", "metrics", "filter_budget.json"), "w"), indent=1)
