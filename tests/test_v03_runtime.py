"""v0.3 regression suite: upstream f1cea07 integration, quantised 1-D biases, native streaming kernel, PTRC
cross-runtime parity (Python / C99 expanded / C99 packed / C99 packed-stream / browser JS), build matrix, ASCE horizon.
Tolerances are the established ones (|dlogit| < 1e-5, actions exact) and are not loosened here."""
import itertools
import json
import os
import shutil
import subprocess
import sys

import numpy as np
import pytest

from ascent import pico, splits
from ascent.filters import OriginalGate, make_filter
from ascent.policy import GRUAgent
from ascent.runtime import build, ptrc

ROOT = splits.ROOT
FX = ptrc.FIXTURES
UPSTREAM_SHA = {  # sonapse-pico-c99 f1cea07, MIT (Gemini 4 Neon); see evidence/external/c99_f1cea07.json
    "gru_quant_bias.pico": "8574993b9333eba71bec2e277b34543861289be3fe97bafa0acd8af5907ca322",
    "gru_quant_bias_trace.bin": "bf1c4543b4d5fff7eac856bbadb579529e4ce0b3089876523082ebfbea2fd875",
    "connectome_mixed.pico": "6a422679f9ff9dba12ed80eb5308228eb7c56d9f898149c0ebb377e104fe4511",
    "connectome_ref_trace.bin": "004bc2c405b50bbad01ac4a32a961886935f90da4e1910ccfb05907b372c64f4",
}
C_MODES = [[], ["--packed"], ["--mode", "expanded"], ["--mode", "packed"], ["--mode", "packed-stream"],
           ["--mode", "packed-stream", "--lazy-bias"], ["--mode", "packed-stream", "--lazy-bias", "--borrow"],
           ["--mode", "auto"]]


@pytest.fixture(scope="module")
def exe():
    p = build.exe_name("c548")
    if not os.path.exists(p):
        try:
            p = build.build("c548")[0]
        except Exception as e:  # noqa: BLE001
            pytest.skip(f"no C compiler: {e}")
    return p


def cverify(exe, model, trace, flags):
    r = subprocess.run([exe, "verify", str(model), str(trace)] + flags, capture_output=True, text=True)
    assert r.returncode in (0, 1), r.stderr
    return json.loads(r.stdout)


def rand_gru(rng, in_dim, H, out=4, scale=0.6):
    return {"w_ih": rng.normal(0, scale, (3 * H, in_dim)), "w_hh": rng.normal(0, scale, (3 * H, H)),
            "b_ih": rng.normal(0, scale, 3 * H), "b_hh": rng.normal(0, scale, 3 * H),
            "head_w": rng.normal(0, scale, (out, H)), "head_b": rng.normal(0, scale, out)}


def ref_trace(path, data, in_dim, rng, episodes=3, steps=40):
    _, T = pico.parse(data)
    ag = GRUAgent(T)
    eps = []
    for e in range(episodes):
        ag.reset(1)
        st = []
        for _ in range(steps):
            x = (rng.random(in_dim) < 0.3).astype(np.float32)
            a = int(ag.step(x)[0])
            st.append((x, ag.logits[0].astype(np.float32), a))
        eps.append((e, st, 0))
    ptrc.write(path, eps, in_dim, 4)


# ------------------------------------------------------------------ upstream integration
def test_vendored_runtime_is_upstream_f1cea07():
    import hashlib
    h = hashlib.sha256(open(os.path.join(ROOT, "runtimes", "c99", "vendor", "pico_runtime.c"), "rb").read()).hexdigest()
    assert h == "d45d363a7fc56d1594a209537a8b4f5b53ff18232a313f786094c65d8dfb41dc"
    for f, s in UPSTREAM_SHA.items():
        assert hashlib.sha256(open(os.path.join(FX, f), "rb").read()).hexdigest() == s


@pytest.mark.parametrize("flags", C_MODES)
def test_upstream_quant_bias_fixture_all_c_modes(exe, flags):
    d = cverify(exe, os.path.join(FX, "gru_quant_bias.pico"), os.path.join(FX, "gru_quant_bias_trace.bin"), flags)
    assert d["pass"] and d["steps"] == 240 and d["action_matches"] == 240


@pytest.mark.parametrize("flags", [[], ["--packed"]])
def test_upstream_connectome_fixture(exe, flags):
    d = cverify(exe, os.path.join(FX, "connectome_mixed.pico"), os.path.join(FX, "connectome_ref_trace.bin"), flags)
    assert d["pass"] and d["steps"] == 250


def test_upstream_fixture_python_and_js():
    m, t = os.path.join(FX, "gru_quant_bias.pico"), os.path.join(FX, "gru_quant_bias_trace.bin")
    assert ptrc.verify_py(m, t)["pass"]
    j = ptrc.verify_js(m, t)
    assert j.get("skipped") or j["pass"]


# ------------------------------------------------------------------ all 1-D bias representations, odd dims
V1_BIAS = ["f32", "f16", 8, 4]


@pytest.mark.parametrize("bias,in_dim,H", list(itertools.product(V1_BIAS, [7, 55], [5, 8])))
def test_v1_bias_representations(exe, tmp_path, bias, in_dim, H):
    rng = np.random.default_rng([in_dim, H, V1_BIAS.index(bias)])
    T = rand_gru(rng, in_dim, H)
    data = pico.write_v1(T, {"kind": "gru", "in_dim": in_dim, "hidden": H}, bits=4,
                         bits_map={"b_ih": bias, "b_hh": bias, "head_b": bias, "w_hh": 8, "head_w": "f16"})
    m, tr = tmp_path / "m.pico", tmp_path / "t.ptrc"
    m.write_bytes(data)
    ref_trace(tr, data, in_dim, rng)
    for f in C_MODES:
        d = cverify(exe, m, tr, f)
        assert d["pass"], (bias, f, d)
    if shutil.which("node"):
        assert ptrc.verify_js(str(m), str(tr))["pass"]


V2_CODES = [2, 3, 4, 8, 16, 32]


@pytest.mark.parametrize("wcode,bcode", [(w, b) for w in V2_CODES for b in V2_CODES])
def test_v2_mixed_precision_stream_kernel(exe, tmp_path, wcode, bcode):
    """Every weight code x every bias code: non-byte-aligned INT3/INT2 codes, signed decoding, row scales,
    quantised 1-D biases; streaming kernel (cached and lazy bias) must match the FP32 expansion."""
    H, in_dim = 5, 55
    rng = np.random.default_rng([wcode, bcode])
    T = rand_gru(rng, in_dim, H)
    bm = {"w_ih": wcode, "w_hh": 3 if wcode != 3 else 2, "head_w": wcode, "b_ih": bcode, "b_hh": bcode, "head_b": bcode}
    data = pico.write_v2(T, H, bm, in_dim=in_dim)
    m, tr = tmp_path / "m.pico", tmp_path / "t.ptrc"
    m.write_bytes(data)
    ref_trace(tr, data, in_dim, rng)
    for f in C_MODES:
        d = cverify(exe, m, tr, f)
        assert d["pass"], (wcode, bcode, f, d)


def test_long_horizon_stream_no_drift(exe, tmp_path):
    """5,000 recurrent steps in one episode: no accumulating state corruption between kernels."""
    rng = np.random.default_rng(7)
    T = rand_gru(rng, 55, 9, scale=0.4)
    data = pico.write_v2(T, 9, {"w_ih": 3, "w_hh": 3, "head_w": 4, "b_ih": 16, "b_hh": 8, "head_b": 32})
    m, tr = tmp_path / "m.pico", tmp_path / "t.ptrc"
    m.write_bytes(data)
    ref_trace(tr, data, 55, rng, episodes=1, steps=5000)
    for f in C_MODES:
        assert cverify(exe, m, tr, f)["pass"]


def test_stream_selftest_rejects_malformed_v2(exe):
    m = os.path.join(ROOT, "models", "finalists", "ascent_pico4_512.pico")
    r = subprocess.run([exe, "selftest", m], capture_output=True, text=True)
    assert r.returncode == 0 and "selftest OK" in r.stdout and "rejected by stream loader" in r.stdout


def test_truncated_trace_is_an_error(exe, tmp_path):
    t = open(os.path.join(FX, "gru_quant_bias_trace.bin"), "rb").read()
    p = tmp_path / "t.bin"
    p.write_bytes(t[:-7])
    r = subprocess.run([exe, "verify", os.path.join(FX, "gru_quant_bias.pico"), str(p)], capture_output=True, text=True)
    assert r.returncode == 3
    with pytest.raises(ValueError):
        ptrc.read(str(p))


def test_unknown_mode_rejected(exe):
    r = subprocess.run([exe, "info", os.path.join(FX, "gru_quant_bias.pico"), "--mode", "turbo"], capture_output=True, text=True)
    assert r.returncode == 1 and "unknown --mode" in r.stderr


# ------------------------------------------------------------------ memory accounting
def test_stream_memory_accounting(exe):
    m = os.path.join(ROOT, "models", "finalists", "ascent_plus52_10k.pico")
    info = lambda *f: json.loads(subprocess.run([exe, "info", m, *f], capture_output=True, text=True).stdout)
    legacy = info()
    assert legacy["weight_ram_bytes"] == 68864  # the externally reported figure = expanded FP32 weights only
    s = info("--mode", "packed-stream")
    assert s["weight_ram_bytes"] == 9774 + 4 * (6 * 52 + 4)  # file copy + FP32 bias cache
    lz = info("--mode", "packed-stream", "--lazy-bias")
    assert lz["weight_ram_bytes"] == 9774 and lz["bias_cache_bytes"] == 0
    br = info("--mode", "packed-stream", "--lazy-bias", "--borrow")
    assert br["weight_ram_bytes"] == 0 and br["flash_weight_bytes"] == 9774


# ------------------------------------------------------------------ 2,287-action benchmark (sonapse-pico-c99 report)
def test_core28_test0_2287_actions(exe, tmp_path):
    m = os.path.join(ROOT, "models", "finalists", "ascent_core28_5k.pico")
    tr = tmp_path / "core28.ptrc"
    g = ptrc.gen(m, str(tr), 50)
    assert g["steps"] == 2287
    assert ptrc.verify_py(m, str(tr))["pass"]
    for f in C_MODES:
        d = cverify(exe, m, tr, f)
        assert d["pass"] and d["action_matches"] == 2287


# ------------------------------------------------------------------ build matrix + ASCE horizon
def test_build_tags_and_diagnostics():
    for t in ["orig", "c1060", "c548", "c420", "c292", "c164", "c100", "orig120", "c854", "c2180"]:
        build.tag_config(t)
    with pytest.raises(ValueError, match="unknown runtime tag"):
        build.tag_config("bogus")
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "src")
    env = dict(os.environ, PYTHONPATH=os.pathsep.join([src, os.environ.get("PYTHONPATH", "")]))
    r = subprocess.run([sys.executable, "-m", "ascent.runtime.build", "--tags", "bogus"], capture_output=True, text=True, env=env)
    assert r.returncode == 2 and "unknown tag" in r.stderr


def test_build_profiles_keep_v02_defaults():
    # strict is the default and uses the v0.2 flags (-O2, no reassociation); simd is opt-in and named separately
    assert build.PROFILES["strict"] == ("-O2", [])
    assert "-fassociative-math" in build.PROFILES["simd"][1]
    assert build.exe_name("c548") != build.exe_name("c548", profile="simd")
    assert build.exe_name("c548", profile="simd").replace(".exe", "").endswith("c548_simd")

def test_orig_tag_builds():
    try:
        out, _ = build.build("orig")
    except RuntimeError as e:
        if "Permission denied" in str(e):
            pytest.skip("executable locked by another process")
        raise
    except FileNotFoundError:
        pytest.skip("no compiler")
    s = json.loads(subprocess.run([out, "sizes"], capture_output=True, text=True).stdout)
    assert s["asce_orig_t"] == 4112 and s["asce_max_steps"] == 60


def test_original_gate_horizon():
    g = OriginalGate()
    g.reset(1)
    x = np.zeros((1, 55), np.float32)
    x[0, 50] = 1
    for _ in range(60):
        g.step(x)
    with pytest.raises(RuntimeError, match="60-step"):
        g.step(x)
    g = make_filter("asce_original120")
    g.reset(1)
    for _ in range(120):
        g.step(x)
    assert g.state_bytes == 8208


def test_original_gate_120_matches_60_within_contract():
    rng = np.random.default_rng(3)
    a, b = OriginalGate(), OriginalGate(120)
    a.reset(2), b.reset(2)
    for t in range(60):
        x = (rng.random((2, 55)) < 0.2).astype(np.float32)
        x[:, 50:55] = 0
        x[:, 50 + t % 4] = 1
        ya, ga = a.step(x)
        yb, gb = b.step(x)
        assert np.array_equal(ya, yb) and np.array_equal(ga, gb)
