import json, os, shutil, subprocess, sys
import pytest
from ascent import agents as A, splits

ROOT = splits.ROOT


@pytest.mark.skipif(shutil.which("node") is None, reason="node not installed")
def test_js_core_parity(tmp_path):
    A.fetch_baselines()
    fx = tmp_path / "fx.json"
    subprocess.run([sys.executable, os.path.join(ROOT, "scripts", "web_fixtures.py"), str(fx), A.STUDENT], check=True)
    out = subprocess.run(["node", os.path.join(ROOT, "scripts", "web_parity.js"), str(fx)], capture_output=True, text=True, check=True)
    for r in json.loads(out.stdout):
        assert r["sha256_js"] == r["sha256_py"]
        assert r["action_eq"] == r["steps"] and r["gate_eq"] == r["steps"] and r["obs_eq"] == r["steps"]
        assert r["final_pos_match"]
