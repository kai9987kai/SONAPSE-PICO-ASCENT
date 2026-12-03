"""Build the C99 agent with zig cc (pip install ziglang) or $CC. Filter configurations are compile-time.

Every executable contains both filters (`--filter orig` and `--filter compact`); a tag picks the compile-time
configuration:
  compact tags  c1060 c548 c420 c292 c164 c100  (16-cell torus; v0.1/v0.2)
                c854 c2180                       (20- and 32-cell torus for large worlds; v0.3)
  orig          default compact config (c548) and the original filter's 60-step contract; the tag documented in
                the README since v0.1, which raised KeyError before v0.3
  orig120       original filter with a 120-step horizon (wider keys, 1,024-slot table) for big15/big17 worlds
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys

from .. import splits

C_DIR = os.path.join(splits.ROOT, "runtimes", "c99")
BUILD = os.path.join(C_DIR, "build")
SRCS = ["ascent_cli.c", "ascent_v2.c", "ascent_stream.c", "asce_filter.c", os.path.join("vendor", "pico_runtime.c")]
COMPACT = {"c1060": (16, 8, 8), "c548": (16, 4, 4), "c420": (16, 3, 3), "c292": (16, 2, 2), "c164": (16, 2, 0),
           "c100": (16, 1, 0), "c854": (20, 4, 4), "c2180": (32, 4, 4)}
# non-compact tags: (compact config, extra defines)
SPECIAL = {"orig": ((16, 4, 4), []), "orig120": ((16, 4, 4), ["-DASCE_MAX_STEPS=120"])}
TAGS = list(COMPACT) + list(SPECIAL)
# Opt-in profile matching sonapse-pico-c99's Makefile reductions (vectorisable FP sums, IEEE Inf/NaN kept). It changes
# summation order, so it is NOT the default: the strict -O2 build stays the reference that v0.1/v0.2 evidence used.
PROFILES = {"strict": ("-O2", []), "simd": ("-O3", ["-fassociative-math", "-fno-signed-zeros", "-fno-trapping-math"])}


def compiler():
    cc = os.environ.get("CC")
    if cc:
        return cc.split()
    for c in ("cc", "gcc", "clang"):
        if shutil.which(c):
            return [c]
    return [sys.executable, "-m", "ziglang", "cc"]


def tag_config(tag):
    if tag in COMPACT:
        return COMPACT[tag], []
    if tag in SPECIAL:
        return SPECIAL[tag]
    raise ValueError(f"unknown runtime tag {tag!r}; supported: {', '.join(TAGS)}")


def exe_name(tag, target=None, profile="strict"):
    if profile != "strict":
        tag = f"{tag}_{profile}"
    win = (target or "").endswith("windows") or (target is None and os.name == "nt") or "windows" in (target or "")
    return os.path.join(BUILD, f"ascent_cli_{tag}{'.exe' if win else ''}" if target is None else
                        f"ascent_cli_{tag}_{target}{'.exe' if 'windows' in target else '.wasm' if 'wasi' in target else ''}")


def _is_windows(target):
    return ("windows" in target) if target else os.name == "nt"


def build(tag="c548", target=None, opt=None, extra=(), profile="strict"):
    (T, wb, rb), defs = tag_config(tag)
    popt, pflags = PROFILES[profile]
    opt = opt or popt
    defs = list(defs) + pflags
    os.makedirs(BUILD, exist_ok=True)
    out = exe_name(tag, target, profile)
    cmd = compiler() + ["-std=c99", opt, "-Wall", "-Wextra", f"-DASCE_T={T}", f"-DASCE_WB={wb}", f"-DASCE_RB={rb}",
                        *defs, "-o", out] + [os.path.join(C_DIR, s) for s in SRCS] + list(extra)
    if target:
        cmd[len(compiler()):len(compiler())] = ["-target", target]
    if _is_windows(target):
        cmd.append("-lpsapi")
    elif not (target and "wasi" in target):
        cmd.append("-lm")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"build failed: {' '.join(cmd)}\n{r.stderr}")
    return out, r.stderr


def build_upstream_cli(target=None, opt="-O2"):
    """Vendored sonapse-pico-c99 `pico_cli` (f1cea07), unmodified. POSIX-only upstream (getrusage), so on Windows
    it can only be cross-compiled (e.g. --target x86_64-linux-gnu) as a portability check, not executed."""
    os.makedirs(BUILD, exist_ok=True)
    out = os.path.join(BUILD, "pico_cli" + (f"_{target}" if target else "") + (".exe" if _is_windows(target) else ""))
    cmd = compiler() + ([("-target"), target] if target else []) + [
        "-std=c99", opt, "-Wall", "-Wextra", "-Wpedantic", "-o", out,
        os.path.join(C_DIR, "vendor", "pico_cli.c"), os.path.join(C_DIR, "vendor", "pico_runtime.c"), "-lm"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        raise RuntimeError(f"build failed: {' '.join(cmd)}\n{r.stderr}")
    return out, r.stderr


def main():
    import argparse
    ap = argparse.ArgumentParser(prog="python -m ascent.runtime.build")
    ap.add_argument("--tags", nargs="*", default=["c548"], help=f"one or more of: {' '.join(TAGS)}")
    ap.add_argument("--targets", nargs="*", default=[None])
    ap.add_argument("--profile", default="strict", choices=list(PROFILES),
                    help="strict (default, reference) or simd (upstream sonapse-pico-c99 reduction flags)")
    ap.add_argument("--upstream-cli", action="store_true", help="also build the vendored sonapse-pico-c99 pico_cli")
    a = ap.parse_args()
    bad = [t for t in a.tags if t not in TAGS]
    if bad:
        ap.error(f"unknown tag(s) {', '.join(bad)}; supported: {' '.join(TAGS)}")
    for t in a.tags:
        for tg in a.targets:
            tg = None if tg in (None, "native") else tg
            out, warn = build(t, tg, profile=a.profile)
            print(out, os.path.getsize(out), "bytes", "(warnings)" if warn.strip() else "")
    if a.upstream_cli:
        for tg in a.targets:
            tg = None if tg in (None, "native") else tg
            out, warn = build_upstream_cli(tg)
            print(out, os.path.getsize(out), "bytes", "(warnings)" if warn.strip() else "")


if __name__ == "__main__":
    main()
