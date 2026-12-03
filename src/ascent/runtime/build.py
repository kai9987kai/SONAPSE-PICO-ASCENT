"""Build the C99 agent with zig cc (pip install ziglang) or $CC. Compact-filter configurations are compile-time."""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

from .. import splits

C_DIR = os.path.join(splits.ROOT, "runtimes", "c99")
BUILD = os.path.join(C_DIR, "build")
SRCS = ["ascent_cli.c", "ascent_v2.c", "asce_filter.c", os.path.join("vendor", "pico_runtime.c")]
COMPACT = {"c1060": (16, 8, 8), "c548": (16, 4, 4), "c420": (16, 3, 3), "c292": (16, 2, 2), "c164": (16, 2, 0),
           "c100": (16, 1, 0)}


def compiler():
    cc = os.environ.get("CC")
    if cc:
        return cc.split()
    for c in ("cc", "gcc", "clang"):
        if shutil.which(c):
            return [c]
    return [sys.executable, "-m", "ziglang", "cc"]


def exe_name(tag, target=None):
    win = (target or "").endswith("windows") or (target is None and os.name == "nt") or "windows" in (target or "")
    return os.path.join(BUILD, f"ascent_cli_{tag}{'.exe' if win else ''}" if target is None else
                        f"ascent_cli_{tag}_{target}{'.exe' if 'windows' in target else '.wasm' if 'wasi' in target else ''}")


def build(tag="c548", target=None, opt="-O2", extra=()):
    os.makedirs(BUILD, exist_ok=True)
    T, wb, rb = COMPACT[tag]
    out = exe_name(tag, target)
    cmd = compiler() + ["-std=c99", opt, "-Wall", "-Wextra", f"-DASCE_T={T}", f"-DASCE_WB={wb}", f"-DASCE_RB={rb}",
                        "-o", out] + [os.path.join(C_DIR, s) for s in SRCS] + list(extra)
    if target:
        cmd[len(compiler()):len(compiler())] = ["-target", target]
    if not (target and "windows" in target) and os.name != "nt" or (target and "windows" not in target):
        cmd.append("-lm")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"build failed: {' '.join(cmd)}\n{r.stderr}")
    return out, r.stderr


def main():
    import argparse
    ap = argparse.ArgumentParser(prog="python -m ascent.runtime.build")
    ap.add_argument("--tags", nargs="*", default=["c548"])
    ap.add_argument("--targets", nargs="*", default=[None])
    a = ap.parse_args()
    for t in a.tags:
        for tg in a.targets:
            tg = None if tg in (None, "native") else tg
            out, warn = build(t, tg)
            print(out, os.path.getsize(out), "bytes", "(warnings)" if warn.strip() else "")


if __name__ == "__main__":
    main()
