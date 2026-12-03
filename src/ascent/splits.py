"""Versioned layout splits and leakage guards (dataset version `ascent-splits-v1`).

A layout is identified by its seed; equivalence is checked by `GridWorld.fingerprint()`.
Rules enforced in code:
* training / pruning calibration / filter tuning / hyperparameter selection may use only `train`, `dev`, `validation`.
* `public_test` is reported, never used for selection.
* `locked_final` refuses to run unless `evidence/manifests/FREEZE.json` exists and lists the exact SHA-256 of every
  model being evaluated (configs are frozen before the set is opened).
* historical sets reproduce prior reports only (they have been publicly examined; not evidence of generalisation).
"""
from __future__ import annotations

import json
import os

VERSION = "ascent-splits-v1"

SPLITS = {
    "train": (10_000, 900_000),
    "dev": (1_000_000, 1_000_512),
    "validation": (1_500_000, 1_501_024),
    "public_test": (2_600_000, 2_602_048),
    "ood": (2_700_000, 2_701_024),
    "locked_final": (3_200_000, 3_204_096),
    # historical, reproduction only
    "hist_test0_200": (2_000_000, 2_000_200),
    "hist_test0p100k_128": (2_100_000, 2_100_128),
    "hist_replay_200": (2_100_000, 2_100_200),
    "hist_fresh_256": (2_473_000, 2_473_256),
}

SELECTION_ALLOWED = {"train", "dev", "validation"}
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FREEZE = os.path.join(ROOT, "evidence", "manifests", "FREEZE.json")


class LeakageError(RuntimeError):
    pass


def seeds(split: str, n: int | None = None):
    a, b = SPLITS[split]
    if n is not None:
        b = min(b, a + n)
    return range(a, b)


def split_of(seed: int):
    for k, (a, b) in SPLITS.items():
        if a <= seed < b and not k.startswith("hist_"):
            return k
    return None


def assert_selection_ok(seed_iter, purpose="selection"):
    for s in seed_iter:
        sp = split_of(s)
        if sp not in SELECTION_ALLOWED:
            raise LeakageError(f"seed {s} (split {sp}) may not be used for {purpose}")


def assert_unlocked(model_shas):
    if not os.path.exists(FREEZE):
        raise LeakageError("locked_final requires evidence/manifests/FREEZE.json (freeze finalists first)")
    frozen = {v["sha256"] if isinstance(v, dict) else v for v in json.load(open(FREEZE))["models"].values()}
    missing = [s for s in model_shas if s not in frozen]
    if missing:
        raise LeakageError(f"models not frozen before opening locked_final: {missing}")
