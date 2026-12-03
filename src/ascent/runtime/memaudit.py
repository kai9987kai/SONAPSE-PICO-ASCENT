"""v0.3 runtime memory + latency audit across execution modes (python -m ascent.runtime.memaudit).

Every number comes from the C executable (`info`, `bench`) or from file sizes; nothing is estimated except where a
column says so. Accounting boundary, identical for every mode (so savings cannot come from moving the boundary):

  weight_ram      heap bytes holding weights: expanded FP32 arrays, vendored packed tensors (+FP32 row scales),
                  or the stream kernel's retained file copy (+FP32 bias cache unless --lazy-bias)
  flash_weight    bytes executed in place from a borrowed image (--borrow); 0 otherwise
  agent           recurrent state h + gate scratch + logits (heap)
  descriptors     model/tensor structs
  filter          ASCE state (c548 = 548 B, original = 4,112 B)
  incremental_ram weight_ram + agent + descriptors + filter  (excludes CRT, stack, executable image)
  process_peak    OS peak working set / max RSS of the whole process (dominated by the C runtime, reported for context)
Stack use is not measured (no portable probe); the step functions use no VLAs and no recursion.
"""
from __future__ import annotations

import json
import os
import platform
import subprocess
import time

from .. import splits
from . import build

ROOT = splits.ROOT
MODES = [("legacy", []), ("legacy --packed", ["--packed"]), ("expanded", ["--mode", "expanded"]),
         ("packed", ["--mode", "packed"]), ("packed-stream", ["--mode", "packed-stream"]),
         ("packed-stream lazy-bias", ["--mode", "packed-stream", "--lazy-bias"]),
         ("packed-stream lazy-bias borrow", ["--mode", "packed-stream", "--lazy-bias", "--borrow"])]
BUDGETS = [1024, 2048, 4096, 8192, 16384, 32768, 65536]


def _json(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return json.loads(r.stdout.strip().splitlines()[-1])


def audit(models=None, iters=100000, out=None):
    exe = build.exe_name("c548")
    if not os.path.exists(exe):
        exe = build.build("c548")[0]
    fin = os.path.join(ROOT, "models", "finalists")
    models = models or [os.path.join(fin, f) for f in sorted(os.listdir(fin)) if f.endswith(".pico")] + [
        os.path.join(ROOT, "models", "baselines", "pico1_teacher.pico")]
    rows = []
    for m in models:
        for label, flags in MODES:
            info = _json([exe, "info", m] + flags)
            row = {"model": os.path.relpath(m, ROOT).replace("\\", "/"), "mode": label, "exec": info["exec"],
                   "file_bytes": info["file_bytes"], "hidden": info["hidden"],
                   "weight_ram": info["weight_ram_bytes"], "bias_cache": info.get("bias_cache_bytes", 0),
                   "flash_weight": info.get("flash_weight_bytes", 0), "agent": info["agent_state_scratch_bytes"],
                   "recurrent_state": info["recurrent_state_bytes"], "descriptors": info["tensor_descriptor_bytes"]}
            for filt, fb in (("none", 0), ("compact", info["filter_compact_bytes"])):
                b = _json([exe, "bench", m, "--iters", str(iters), "--filter", filt] + flags)
                inc = row["weight_ram"] + row["agent"] + row["descriptors"] + fb
                rows.append(dict(row, filter=filt, filter_bytes=fb, incremental_ram=inc,
                                 median_us=b["median_us"], p95_us=b["p95_us"], p99_us=b["p99_us"],
                                 mean_us=b["mean_us"], throughput_steps_s=b["throughput_steps_s"],
                                 process_peak_bytes=b.get("process_peak_bytes")))
    # embedded fit table: smallest budget that holds incremental RAM (compact filter)
    fit = []
    for r in rows:
        if r["filter"] != "compact":
            continue
        fit.append({"model": r["model"], "mode": r["mode"], "ram_bytes": r["incremental_ram"],
                    "flash_bytes": r["flash_weight"], "fits_ram_budget": next((b for b in BUDGETS if r["incremental_ram"] <= b), None)})
    doc = {"generated": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "exe": os.path.basename(exe),
           "exe_bytes": os.path.getsize(exe), "platform": platform.platform(), "machine": platform.machine(),
           "iters": iters, "accounting": __doc__, "rows": rows, "embedded_fit": fit,
           "note": "Embedded fit is a simulated RAM budget for the inference working set only (no CRT, stack or "
                   "firmware image); no physical microcontroller was tested."}
    out = out or os.path.join(ROOT, "evidence", "metrics", "runtime_memory_v03.json")
    with open(out, "w") as f:
        json.dump(doc, f, indent=1)
    return doc


def main():
    import argparse
    ap = argparse.ArgumentParser(prog="python -m ascent.runtime.memaudit")
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--iters", type=int, default=100000)
    ap.add_argument("--out")
    a = ap.parse_args()
    d = audit(a.models, a.iters, a.out)
    for r in d["rows"]:
        if r["filter"] == "compact":
            print(f"{r['model'][-28:]:28s} {r['mode']:32s} ram={r['incremental_ram']:7d} flash={r['flash_weight']:6d} "
                  f"p50={r['median_us']:.2f}us p99={r['p99_us']:.2f}us")


if __name__ == "__main__":
    main()
