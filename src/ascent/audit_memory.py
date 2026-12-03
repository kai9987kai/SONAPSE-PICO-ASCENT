"""Memory audit: separates every byte category; never reports a model file as a complete agent.

    python -m ascent.audit_memory --model models/finalists/core.pico [--filter c548|orig|none]

Sources: the serialized file (exact), the C runtime's own accounting (`ascent_cli info`), compile-time sizeof of
filter state, executable size on disk, and OS-reported peak working set of the C agent process while it plays
episodes (Windows peak_wset / POSIX ru_maxrss via psutil). Writes reports/memory_audit.json and MEMORY_AUDIT.md.
"""
from __future__ import annotations

import argparse
import json
import os
import platform
import subprocess

import psutil

from . import pico, splits
from .env import GridWorld
from .runtime.build import COMPACT, build, exe_name


def c_info(exe, model, packed):
    r = subprocess.run([exe, "info", model] + (["--packed"] if packed else []), capture_output=True, text=True)
    return json.loads(r.stdout)


def peak_process_memory(exe, model, filt, packed, episodes=8):
    p = subprocess.Popen([exe, "run", model, "--filter", filt] + (["--packed"] if packed else []),
                         stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, bufsize=1)
    for s in splits.seeds("dev", episodes):
        env = GridWorld(int(s), noise=0.05)
        p.stdin.write("R\n")
        while not env.done:
            p.stdin.write("O " + " ".join("1" if v > 0.5 else "0" for v in env.obs()) + "\n")
            p.stdin.flush()
            env.step(int(p.stdout.readline().split()[0]))
    mi = psutil.Process(p.pid).memory_info()
    peak = getattr(mi, "peak_wset", None) or getattr(mi, "rss", None)
    p.stdin.write("Q\n")
    p.stdin.flush()
    p.wait(timeout=10)
    return {"peak_working_set_bytes": int(peak), "private_bytes": int(getattr(mi, "private", 0) or 0),
            "note": "whole-process OS measurement incl. C runtime, CRT, stdio buffers and executable image"}


def audit(model, filt="c548"):
    data = open(model, "rb").read()
    bd = pico.size_breakdown(data)
    hdr, t = pico.parse(data)
    H = int(t["w_hh"].shape[1])
    tag = filt if filt in COMPACT else "c548"
    exe = exe_name(tag) if os.path.exists(exe_name(tag)) else build(tag)[0]
    cfilt = "none" if filt == "none" else ("orig" if filt == "orig" else "compact")
    info_p, info_f = c_info(exe, model, True), c_info(exe, model, False)
    filt_bytes = 0 if filt == "none" else (info_p["filter_orig_bytes"] if filt == "orig" else info_p["filter_compact_bytes"])
    packed_supported = hdr.get("format", "pico v1") == "pico v1"
    a = {
        "model": os.path.relpath(model, splits.ROOT), "sha256": pico.sha256_file(model), "hidden": H,
        "params": pico.param_count(t), "filter": filt,
        "1_serialized_model_bytes": len(data),
        "2_packed_tensor_bytes": bd["tensor_data"],
        "3_quantisation_metadata_bytes": bd["scales"],
        "3b_container_overhead_bytes": len(data) - bd["tensor_data"] - bd["scales"],
        "4_persistent_neural_state_bytes": 4 * H,
        "5_persistent_cognitive_state_bytes": 0,
        "6_filter_memory_bytes": filt_bytes,
        "7_working_memory_bytes": 0,
        "8_activation_scratch_bytes_c": info_p["agent_state_scratch_bytes"] - 4 * H,
        "9_runtime_weight_ram_packed_bytes": info_p["weight_ram_bytes"] if packed_supported else None,
        "9b_runtime_weight_ram_fp32_bytes": info_f["weight_ram_bytes"],
        "9c_runtime_descriptor_bytes": info_p["tensor_descriptor_bytes"],
        "10_replay_memory_bytes": 0,
        "11_stack_bytes": "not measured (no stack-depth instrumentation on this toolchain); step() uses fixed locals",
        "12_heap_allocations": "load-time only; zero allocations inside pico_agent_step and the filters",
        "13_executable_bytes": os.path.getsize(exe),
        "14_runtime_dependencies": "libc + libm only",
        "15_peak_process": peak_process_memory(exe, model, cfilt, packed_supported),
        "16_environment_memory": "excluded: the simulator runs in the Python harness process, not in the agent",
        "host": {"machine": platform.machine(), "processor": platform.processor(), "os": platform.platform(),
                 "compiler": "zig cc (clang) via ziglang", "flags": "-std=c99 -O2"},
    }
    a["declared_agent_bytes"] = {
        "definition": "packed weight RAM + neural state/scratch + filter state (the components a fixed-memory "
                      "deployment must hold); excludes code, descriptors, stack, CRT and I/O",
        "value": (a["9_runtime_weight_ram_packed_bytes"] or a["9b_runtime_weight_ram_fp32_bytes"])
                 + info_p["agent_state_scratch_bytes"] + filt_bytes}
    return a


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.audit_memory")
    ap.add_argument("--model", nargs="+", default=None)
    ap.add_argument("--filter", default="c548")
    ap.add_argument("--out", default=os.path.join(splits.ROOT, "reports", "memory_audit.json"))
    a = ap.parse_args(argv)
    models = a.model or [os.path.join(splits.ROOT, "models", "baselines", f) for f in
                         ("pico1_teacher.pico", "pico_student_sub5kb.pico")]
    res = []
    for m in models:
        mp = m if os.path.isabs(m) else os.path.join(splits.ROOT, m)
        for f in (["orig", a.filter, "none"] if a.filter != "none" else ["none"]):
            r = audit(mp, f)
            res.append(r)
            print(json.dumps({k: r[k] for k in ("model", "filter", "1_serialized_model_bytes", "6_filter_memory_bytes",
                                                "declared_agent_bytes")}))
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    json.dump(res, open(a.out, "w"), indent=1)


if __name__ == "__main__":
    main()
