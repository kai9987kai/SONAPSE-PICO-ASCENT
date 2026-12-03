"""Prepare (and optionally upload) the public evidence database and model repository.

    python -m ascent.publish --dry-run            # build release/ folders, list every file + sha256, upload nothing
    python -m ascent.publish --push               # upload with huggingface_hub (requires HF auth); never default

Targets: dataset Kai9987kai/SONAPSE-PICO-ASCENT-Evidence, model Kai9987kai/SONAPSE-PICO-ASCENT.
Excluded by construction: the historical student (no licence), locked-final seeds until FREEZE.json exists and the
final evaluation has been run, logs, caches, credentials.
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import json
import os
import shutil

import pandas as pd

from . import splits

R = splits.ROOT
REL = os.path.join(R, "release")
DATASET, MODEL = "Kai9987kai/SONAPSE-PICO-ASCENT-Evidence", "Kai9987kai/SONAPSE-PICO-ASCENT"
EXCLUDE = ("pico_student_sub5kb.pico",)


def sha(p):
    return hashlib.sha256(open(p, "rb").read()).hexdigest()


def build():
    if os.path.exists(REL):
        shutil.rmtree(REL)
    ds, md = os.path.join(REL, "dataset"), os.path.join(REL, "model")
    os.makedirs(ds)
    os.makedirs(md)
    locked_ok = os.path.exists(splits.FREEZE)
    for p in glob.glob(os.path.join(R, "evidence", "**", "*"), recursive=True):
        if os.path.isdir(p):
            continue
        rel = os.path.relpath(p, os.path.join(R, "evidence"))
        if "locked_final" in rel and not locked_ok:
            continue
        dst = os.path.join(ds, rel)
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(p, dst)
        if p.endswith(".parquet"):
            pd.read_parquet(p).to_csv(os.path.splitext(dst)[0] + ".csv", index=False)
    for sub in ("reports", "docs"):
        shutil.copytree(os.path.join(R, sub), os.path.join(ds, sub))
    for p in glob.glob(os.path.join(R, "models", "**", "*"), recursive=True):
        if os.path.isdir(p) or os.path.basename(p) in EXCLUDE:
            continue
        dst = os.path.join(md, os.path.relpath(p, os.path.join(R, "models")))
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copy2(p, dst)
    lab = os.path.join(R, "web", "index.html")  # single-file browser lab: teacher (MIT) + finalists only
    if os.path.exists(lab):
        os.makedirs(os.path.join(md, "lab"), exist_ok=True)
        shutil.copy2(lab, os.path.join(md, "lab", "index.html"))
    for f, dst in (("HF_DATASET_CARD.md", ds), ("HF_MODEL_CARD.md", md)):
        src = os.path.join(R, "docs", f)
        if os.path.exists(src):
            shutil.copy2(src, os.path.join(dst, "README.md"))
    man = {}
    for root in (ds, md):
        for p in glob.glob(os.path.join(root, "**", "*"), recursive=True):
            if os.path.isfile(p):
                man[os.path.relpath(p, REL).replace("\\", "/")] = {"bytes": os.path.getsize(p), "sha256": sha(p)}
    json.dump(man, open(os.path.join(REL, "RELEASE_MANIFEST.json"), "w"), indent=1)
    return man


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.publish")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--dry-run", action="store_true", default=True)
    g.add_argument("--push", action="store_true")
    a = ap.parse_args(argv)
    man = build()
    tot = sum(v["bytes"] for v in man.values())
    print(f"release/ prepared: {len(man)} files, {tot / 1e6:.2f} MB -> dataset {DATASET}, model {MODEL}")
    if not a.push:
        print("dry run: nothing uploaded. Use --push after authenticating with Hugging Face.")
        return
    from huggingface_hub import HfApi  # optional dependency
    api = HfApi()
    for repo, kind, folder in ((DATASET, "dataset", "dataset"), (MODEL, "model", "model")):
        api.create_repo(repo, repo_type=kind, exist_ok=True)
        api.upload_folder(repo_id=repo, repo_type=kind, folder_path=os.path.join(REL, folder),
                          commit_message="SONAPSE-PICO-ASCENT release sync")  # content-addressed: unchanged files dedupe
        print("uploaded", repo)


if __name__ == "__main__":
    main()
