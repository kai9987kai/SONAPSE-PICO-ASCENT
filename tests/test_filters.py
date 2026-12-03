import numpy as np
from ascent import agents as A, rollout, splits
from ascent.env import GridWorld
from ascent.filters import CompactGate, OriginalGate, FilteredAgent, COMPACT_PRESETS


def test_clean_bypass_never_changes_clean_input():
    for f in [OriginalGate()] + [CompactGate(*v) for v in COMPACT_PRESETS.values()]:
        ag = FilteredAgent(A.make("student"), f)
        r = rollout.run(ag, splits.seeds("dev", 32))
        assert not r["gate"].any(), f.name


def test_gate_activates_under_noise_and_helps():
    seeds = splits.seeds("dev", 64)
    raw = rollout.run(A.make("teacher"), seeds, noise=0.05)["success"].sum()
    g = rollout.run(A.make("teacher+asce_original"), seeds, noise=0.05)
    assert g["gate"].all() and g["success"].sum() > raw


def test_module_isolation_filter_does_not_touch_action_bits():
    f = OriginalGate(); f.reset(1)
    e = GridWorld(5, noise=0.2)
    for a in [3, 3, 1, 2, 0]:
        x = e.obs(); y, _ = f.step(x[None])
        assert np.array_equal(y[0, 50:], x[50:])
        e.step(a)


def test_compact_state_bytes():
    assert CompactGate(16, 4, 4).state_bytes == 548
    assert CompactGate(16, 1, 0).state_bytes == 100


def test_original_parity_with_pinned_reference():
    from ascent.reproduce import filter_parity, load_reference_wrapper
    Ref = load_reference_wrapper()
    if Ref is None:
        import pytest; pytest.skip("reference source unavailable offline")
    r = filter_parity(Ref, list(splits.seeds("hist_fresh_256", 8)), 0.05)
    assert r["vectors"] == r["vectors_equal"] and r["traces_equal"] == r["episodes"]


def test_dynamic_env_changes_walls_and_keeps_reachability():
    from ascent.env import VARIANTS, bfs_dist
    e = GridWorld(1_000_001, **VARIANTS["dynamic"])
    w0 = e.walls.copy()
    while not e.done and e.t < 16:
        e.step(0)
    if e.t >= 15 and e.changed_cells:
        assert (e.walls != w0).any()
        d = bfs_dist(e.walls, e.pos)
        assert all(d[r] >= 0 for r in e.res)
