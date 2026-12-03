import numpy as np
import pytest
from ascent import agents as A, rollout, splits
from ascent.env import GridWorld
from ascent.policy import GRUAgent


def test_env_deterministic_and_fingerprint():
    a, b = GridWorld(1234), GridWorld(1234)
    assert a.fingerprint() == b.fingerprint()
    assert np.array_equal(a.obs(), b.obs())
    assert GridWorld(1235).fingerprint() != a.fingerprint()


def test_env_matches_original_obs_semantics():
    e = GridWorld(2_000_000)
    o = e.obs()
    assert o.shape == (55,) and o[12] == 0 and o[37] == 0 and o[50:].sum() == 0


def test_state_reset():
    ag = A.make("student")
    ag.reset(2)
    ag.step(np.ones((2, 55), np.float32))
    ag.reset(2)
    assert not ag.h.any()


def test_historical_student_counts():
    A.fetch_baselines()
    s = A.make("student")
    assert int(rollout.run(s, splits.seeds("hist_test0_200"))["success"].sum()) == 92
    assert int(rollout.run(s, splits.seeds("hist_test0p100k_128"))["success"].sum()) == 77


def test_teacher_test0_83_percent():
    t = A.make("teacher")
    assert int(rollout.run(t, splits.seeds("hist_test0_200"))["success"].sum()) == 166


def test_leakage_guards():
    with pytest.raises(splits.LeakageError):
        splits.assert_selection_ok(splits.seeds("public_test", 3))
    with pytest.raises(splits.LeakageError):
        splits.assert_selection_ok(splits.seeds("locked_final", 3))
    splits.assert_selection_ok(splits.seeds("dev", 3))


def test_splits_disjoint_and_no_duplicate_layouts():
    ranges = sorted(v for k, v in splits.SPLITS.items() if not k.startswith("hist_"))
    for (a0, a1), (b0, b1) in zip(ranges, ranges[1:]):
        assert a1 <= b0
    fp = {}
    for sp in ("dev", "validation", "public_test"):
        for s in splits.seeds(sp, 128):
            f = GridWorld(s).fingerprint()
            assert f not in fp, (s, fp.get(f))
            fp[f] = s


def test_locked_final_requires_freeze(tmp_path, monkeypatch):
    monkeypatch.setattr(splits, "FREEZE", str(tmp_path / "none.json"))
    with pytest.raises(splits.LeakageError):
        splits.assert_unlocked(["abc"])
