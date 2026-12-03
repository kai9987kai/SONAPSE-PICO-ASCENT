"""Export / convert checkpoints and write manifests.

    python -m ascent.export --format pico                       # (re)write manifests for models/finalists/*.pico
    python -m ascent.export --model in.pico --to v2 --bits 4 --out out.pico   # lossless v1 INT4 -> v2 INT4 etc.
"""
from __future__ import annotations

import argparse
import glob
import json
import os

from . import pico, splits


def manifest(path):
    data = open(path, "rb").read()
    hdr, t = pico.parse(data)
    side = path + ".json"
    train = json.load(open(side)) if os.path.exists(side) else {}
    return {"file": os.path.basename(path), "bytes": len(data), "kib": round(len(data) / 1024, 3), "sha256": pico.sha256_file(path),
            "format": hdr.get("format", "pico v1"), "hidden": int(t["w_hh"].shape[1]), "params": pico.param_count(t),
            "byte_breakdown": pico.size_breakdown(data),
            "training": {k: train.get(k) for k in ("train_seed", "best_round", "wall_s", "config", "history")} if train else None}


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.export")
    ap.add_argument("--format", default="pico")
    ap.add_argument("--model")
    ap.add_argument("--to", choices=["v1", "v2"])
    ap.add_argument("--bits", type=int, default=4)
    ap.add_argument("--out")
    a = ap.parse_args(argv)
    if a.model:
        hdr, t = pico.load(a.model)
        H = int(t["w_hh"].shape[1])
        if a.to == "v2":
            data = pico.write_v2(t, H, {"w_ih": a.bits, "w_hh": a.bits, "head_w": a.bits, "b_ih": 16, "b_hh": 16, "head_b": 16})
        else:
            data = pico.write_v1(t, {"kind": "gru", "in_dim": 55, "hidden": H}, bits=a.bits, bias_dtype="f16")
        open(a.out, "wb").write(data)
        print(a.out, len(data), "bytes")
        return
    d = os.path.join(splits.ROOT, "models", "finalists")
    allm = {}
    for p in sorted(glob.glob(os.path.join(d, "*.pico"))):
        m = manifest(p)
        allm[m["file"]] = m
        json.dump(m, open(os.path.splitext(p)[0] + ".manifest.json", "w"), indent=1, default=str)
        print(f"{m['file']:28s} {m['bytes']:7d} B  {m['format']}  H={m['hidden']}  sha256 {m['sha256'][:16]}")
    json.dump(allm, open(os.path.join(d, "MANIFEST.json"), "w"), indent=1, default=str)


if __name__ == "__main__":
    main()
