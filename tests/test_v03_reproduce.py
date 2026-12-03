"""v0.3: baseline artifacts are resolved locally / from a cache / by hash, and a missing or corrupted artifact can never
produce a benchmark report."""
import json
import os
import shutil

import pytest

from ascent import agents as A
from ascent import reproduce


@pytest.fixture
def sandbox(tmp_path, monkeypatch):
    A.fetch_baselines()  # real artifacts must exist (downloaded by hash if needed)
    base = tmp_path / "baselines"
    base.mkdir()
    monkeypatch.setattr(A, "BASE", str(base))
    monkeypatch.setattr(A, "TEACHER", str(base / "pico1_teacher.pico"))
    monkeypatch.setattr(A, "STUDENT", str(base / "pico_student_sub5kb.pico"))
    real = {"pico1_teacher.pico": os.path.join(os.path.dirname(A.__file__), "..", "..", "models", "baselines", "pico1_teacher.pico"),
            "pico_student_sub5kb.pico": os.path.join(os.path.dirname(A.__file__), "..", "..", "models", "baselines", "pico_student_sub5kb.pico")}
    monkeypatch.delenv("ASCENT_ARTIFACT_CACHE", raising=False)
    return base, real


def test_local_artifacts_verified_offline(sandbox):
    base, real = sandbox
    for n, p in real.items():
        shutil.copy(p, base / n)
    out = A.fetch_baselines(offline=True)
    assert all(v["resolved_from"] == "local" for v in out.values())


def test_corrupted_artifact_rejected(sandbox):
    base, real = sandbox
    for n, p in real.items():
        shutil.copy(p, base / n)
    b = bytearray((base / "pico_student_sub5kb.pico").read_bytes())
    b[100] ^= 1
    (base / "pico_student_sub5kb.pico").write_bytes(bytes(b))
    with pytest.raises(A.ArtifactError, match="sha256"):
        A.fetch_baselines(offline=True)


def test_truncated_artifact_rejected(sandbox):
    base, real = sandbox
    for n, p in real.items():
        shutil.copy(p, base / n)
    (base / "pico1_teacher.pico").write_bytes(open(real["pico1_teacher.pico"], "rb").read()[:-1])
    with pytest.raises(A.ArtifactError):
        A.fetch_baselines(offline=True)


def test_missing_artifact_offline_is_an_error(sandbox):
    base, real = sandbox
    shutil.copy(real["pico1_teacher.pico"], base / "pico1_teacher.pico")
    with pytest.raises(A.ArtifactError, match="offline"):
        A.fetch_baselines(offline=True)


def test_cache_resolution_and_corrupt_cache(sandbox, tmp_path, monkeypatch):
    base, real = sandbox
    cache = tmp_path / "cache"
    cache.mkdir()
    for n, p in real.items():
        shutil.copy(p, cache / n)
    monkeypatch.setenv("ASCENT_ARTIFACT_CACHE", str(cache))
    out = A.fetch_baselines(offline=True)
    assert {v["resolved_from"] for v in out.values()} == {"cache"}
    for n in real:
        (base / n).unlink()
    (cache / "pico1_teacher.pico").write_bytes(b"not a model")
    with pytest.raises(A.ArtifactError):
        A.fetch_baselines(offline=True)


def test_reproduce_aborts_before_any_report_on_bad_artifact(sandbox, tmp_path):
    base, real = sandbox
    shutil.copy(real["pico1_teacher.pico"], base / "pico1_teacher.pico")
    (base / "pico_student_sub5kb.pico").write_bytes(b"PICO" + b"\0" * 4568)
    out = tmp_path / "r.json"
    with pytest.raises(A.ArtifactError):
        reproduce.main(["--baseline", "all", "--offline", "--out", str(out)])
    assert not out.exists()


def test_vendored_reference_filter_loads_offline():
    info = {}
    Ref = reproduce.load_reference_wrapper(offline=True, info=info)
    assert Ref is not None and info["source"].startswith("vendored")
    assert info["sha256"] == reproduce.EGO_LICENSED_SHA


def test_regression_compare_flags_removals_and_changes():
    from ascent import regression as R
    base = {"models": {"m.pico": "a"}, "historical_evidence": {"e.json": "x"}, "cli": {"ascent.train": ["--seed"]},
            "registry": {"build_tags": ["c548"], "filter_presets": ["asce_c548"], "env_variants": ["default"],
                         "families": ["narrow"], "splits": {"dev": [1, 2]}}, "web": {"ids": ["ruler"]},
            "tests": "10 passed", "c_runtime": {}}
    same = json.loads(json.dumps(base))
    assert R.compare(base, same)["pass"]
    cand = json.loads(json.dumps(base))
    cand["models"]["m.pico"] = "b"
    cand["cli"]["ascent.train"] = []
    cand["registry"]["splits"]["dev"] = [1, 3]
    cand["web"]["ids"] = []
    cand["tests"] = "9 passed, 1 failed"
    r = R.compare(base, cand)
    assert not r["pass"] and len(r["regressions"]) == 6
