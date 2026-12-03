import os
import pytest
from ascent import agents as A, splits
from ascent.filters import CompactGate, OriginalGate
from ascent.runtime import build
from ascent.runtime.verify import verify


@pytest.fixture(scope="module")
def exe():
    p = build.exe_name("c548")
    if not os.path.exists(p):
        try:
            p = build.build("c548")[0]
        except Exception as e:  # noqa: BLE001
            pytest.skip(f"no C compiler: {e}")
    return p


@pytest.mark.parametrize("model", [A.STUDENT, A.TEACHER])
@pytest.mark.parametrize("filt", ["none", "orig", "compact"])
def test_python_c_parity(exe, model, filt):
    if filt == "compact" and model == A.TEACHER:
        pytest.skip("covered by student")
    fp = {"none": None, "orig": OriginalGate(), "compact": CompactGate(16, 4, 4)}[filt]
    r = verify(model, exe, fp, filt, list(splits.seeds("dev", 6)), 0.05, packed=True)
    assert r["action_eq"] == r["steps"] and r["gate_eq"] == r["steps"] and r["obs_eq"] == r["steps"]
    assert r["max_logit_diff"] < 1e-3 and r["max_hidden_diff"] < 1e-4


def test_c_selftest_rejects_malformed(exe):
    import subprocess
    r = subprocess.run([exe, "selftest", A.STUDENT], capture_output=True, text=True)
    assert r.returncode == 0 and "selftest OK" in r.stdout


def test_c_filter_sizes(exe):
    import json, subprocess
    s = json.loads(subprocess.run([exe, "sizes"], capture_output=True, text=True).stdout)
    assert s["asce_orig_t"] == 4112 and s["asce_compact_t"] == CompactGate(16, 4, 4).state_bytes
