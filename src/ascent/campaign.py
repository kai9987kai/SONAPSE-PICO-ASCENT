"""Research campaign manager (inspired by the SONAPSE-NEXUS research-queue idea; CPU-first, single machine).

    python -m ascent.campaign --profile pilot [--resume] [--workers 4] [--dry-run]

A campaign is configs/campaigns/<profile>.yaml:
    experiments:
      - id: core_s0                       # unique
        config: configs/distillation/core.yaml
        seed: 0
        set: {hidden: 24}                 # optional overrides
        priority: 1                       # lower runs first
        depends: [other_id]               # optional
Features: deterministic run ids (config hash), JSONL ledger (evidence/manifests/ledger.jsonl), resume (a run whose
config hash already completed with an existing artifact is skipped = deduplication), dependency ordering, bounded
retries (max 1), per-run timeout, disk-space guard, CPU worker cap, RAM guard, failure records, progress output.
Never launches remote/paid compute.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time

import psutil
import yaml

from . import splits

LEDGER = os.path.join(splits.ROOT, "evidence", "manifests", "ledger.jsonl")
MIN_FREE_GB = 2.0
MAX_RETRIES = 1


def git_commit():
    try:
        return subprocess.run(["git", "-C", splits.ROOT, "rev-parse", "HEAD"], capture_output=True, text=True,
                              timeout=10).stdout.strip() or None
    except Exception:  # noqa: BLE001
        return None


def resolved(exp):
    cfg = yaml.safe_load(open(os.path.join(splits.ROOT, exp["config"]))) or {}
    cfg.update(exp.get("set", {}))
    return cfg


def run_hash(exp):
    body = json.dumps({"cfg": resolved(exp), "seed": exp.get("seed", 0), "split": splits.VERSION}, sort_keys=True)
    return hashlib.sha256(body.encode()).hexdigest()[:12]


def ledger():
    if not os.path.exists(LEDGER):
        return []
    return [json.loads(line) for line in open(LEDGER) if line.strip()]


def append(rec):
    os.makedirs(os.path.dirname(LEDGER), exist_ok=True)
    with open(LEDGER, "a") as f:
        f.write(json.dumps(rec) + "\n")


def artifact(exp):
    return os.path.join(splits.ROOT, "models", "students", f"{exp['id']}.pico")


def guard():
    free = shutil.disk_usage(splits.ROOT).free / 1e9
    if free < MIN_FREE_GB:
        raise RuntimeError(f"disk guard: only {free:.1f} GB free (< {MIN_FREE_GB} GB)")
    if psutil.virtual_memory().percent > 92:
        return False
    return True


def main(argv=None):
    ap = argparse.ArgumentParser(prog="python -m ascent.campaign")
    ap.add_argument("--profile", default="pilot")
    ap.add_argument("--resume", action="store_true")
    ap.add_argument("--workers", type=int, default=max(1, (os.cpu_count() or 2) // 2))
    ap.add_argument("--timeout-min", type=float, default=240)
    ap.add_argument("--dry-run", action="store_true")
    a = ap.parse_args(argv)
    camp = yaml.safe_load(open(os.path.join(splits.ROOT, "configs", "campaigns", f"{a.profile}.yaml")))
    exps = sorted(camp["experiments"], key=lambda e: e.get("priority", 5))
    done = {r["run_hash"]: r for r in ledger() if r.get("status") == "ok"}
    fails = {}
    for r in ledger():
        if r.get("status") == "failed":
            fails[r["run_hash"]] = fails.get(r["run_hash"], 0) + 1
    todo = []
    for e in exps:
        h = run_hash(e)
        e["_hash"] = h
        if h in done and os.path.exists(artifact(e)) and (a.resume or True):
            print(f"skip   {e['id']:28s} {h} (already completed)")
            continue
        if fails.get(h, 0) > MAX_RETRIES:
            print(f"skip   {e['id']:28s} {h} (failed {fails[h]}x, no further retries)")
            continue
        todo.append(e)
    if a.dry_run:
        for e in todo:
            print(f"queue  {e['id']:28s} {e['_hash']} depends={e.get('depends', [])}")
        return
    finished = {e["id"] for e in exps if e not in todo}
    running = {}
    commit = git_commit()
    os.makedirs(os.path.join(splits.ROOT, "logs"), exist_ok=True)
    while todo or running:
        for eid, (p, e, t0, logf) in list(running.items()):
            rc = p.poll()
            if rc is None and time.time() - t0 > a.timeout_min * 60:
                p.kill()
                rc = -9
            if rc is not None:
                logf.close()
                info_p = artifact(e) + ".json"
                rec = {"run_id": f"{e['id']}-{e['_hash']}", "id": e["id"], "run_hash": e["_hash"], "git_commit": commit,
                       "dataset_version": splits.VERSION, "train_seed": e.get("seed", 0), "config": e["config"],
                       "overrides": e.get("set", {}), "wall_s": time.time() - t0, "status": "ok" if rc == 0 else "failed",
                       "returncode": rc}
                if rc == 0 and os.path.exists(info_p):
                    info = json.load(open(info_p))
                    rec.update({"model_sha256": info["sha256"], "model_bytes": info["bytes"], "params": info["params"],
                                "history": info["history"], "best_round": info["best_round"]})
                append(rec)
                print(f"{rec['status']:6s} {e['id']:28s} {rec['wall_s'] / 60:.1f} min", flush=True)
                del running[eid]
                if rc == 0:
                    finished.add(eid)
        ready = [e for e in todo if all(d in finished for d in e.get("depends", []))]
        while ready and len(running) < a.workers and guard():
            e = ready.pop(0)
            todo.remove(e)
            logf = open(os.path.join(splits.ROOT, "logs", f"{e['id']}.log"), "w")
            cmd = [sys.executable, "-u", "-m", "ascent.train", "--config", os.path.join(splits.ROOT, e["config"]),
                   "--seed", str(e.get("seed", 0)), "--out", artifact(e)]
            if e.get("set"):
                cmd += ["--set"] + [f"{k}={json.dumps(v)}" for k, v in e["set"].items()]
            env = dict(os.environ, ASCENT_THREADS=str(max(1, (os.cpu_count() or 2) // a.workers)))
            p = subprocess.Popen(cmd, cwd=os.path.join(splits.ROOT, "src"), stdout=logf, stderr=subprocess.STDOUT, env=env)
            running[e["id"]] = (p, e, time.time(), logf)
            print(f"start  {e['id']:28s} {e['_hash']}", flush=True)
        if not ready and not running and todo:
            print("blocked: remaining experiments depend on failed runs:", [e["id"] for e in todo])
            break
        time.sleep(5)
    print("campaign finished")


if __name__ == "__main__":
    main()
