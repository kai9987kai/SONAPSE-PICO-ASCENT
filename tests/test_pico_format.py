import hashlib, os, struct
import numpy as np
import pytest
from ascent import pico
from ascent.agents import STUDENT, STUDENT_SHA, TEACHER, TEACHER_SHA, fetch_baselines


@pytest.fixture(scope="module", autouse=True)
def _baselines():
    fetch_baselines()


def test_frozen_sha256():
    assert pico.sha256_file(TEACHER) == TEACHER_SHA
    assert pico.sha256_file(STUDENT) == STUDENT_SHA


def test_teacher_manifest_and_params():
    hdr, t = pico.load(TEACHER)
    assert hdr["model"]["hidden"] == 256 and t["w_ih"].shape == (768, 55)
    assert pico.param_count(t) == 241412          # reported 219,092 does not match the released tensors
    _, s = pico.load(STUDENT)
    assert pico.param_count(s) == 5932 and os.path.getsize(STUDENT) == 4572


def _rand_tensors(H, seed=0):
    r = np.random.default_rng(seed)
    return {"w_ih": r.normal(size=(3 * H, 55)), "w_hh": r.normal(size=(3 * H, H)), "b_ih": r.normal(size=(1, 3 * H)),
            "b_hh": r.normal(size=(1, 3 * H)), "head_w": r.normal(size=(4, H)), "head_b": r.normal(size=(1, 4))}


@pytest.mark.parametrize("bits", [4, 8])
def test_v1_roundtrip_matches_quantiser(bits):
    t = _rand_tensors(7)
    data = pico.write_v1(t, {"kind": "gru", "in_dim": 55, "hidden": 7}, bits=bits, bias_dtype="f16")
    _, back = pico.parse(data)
    for k in ("w_ih", "w_hh", "head_w"):
        np.testing.assert_array_equal(back[k], pico.fake_quant(t[k], bits))
    np.testing.assert_array_equal(back["b_ih"], t["b_ih"].astype(np.float16).astype(np.float32))
    assert pico.write_v1(t, {"kind": "gru", "in_dim": 55, "hidden": 7}, bits=bits) == \
        pico.write_v1(t, {"kind": "gru", "in_dim": 55, "hidden": 7}, bits=bits)   # deterministic


@pytest.mark.parametrize("bits", [2, 3, 4, 8])
def test_v2_roundtrip(bits):
    t = _rand_tensors(5, 1)
    bm = {"w_ih": bits, "w_hh": bits, "head_w": bits, "b_ih": 16, "b_hh": 32, "head_b": 16}
    data = pico.write_v2(t, 5, bm)
    _, back = pico.parse(data)
    for k in ("w_ih", "w_hh", "head_w"):
        np.testing.assert_array_equal(back[k], pico.fake_quant(t[k], bits))
    np.testing.assert_array_equal(back["b_hh"], t["b_hh"].astype(np.float32))


def test_bitpack_inverse():
    r = np.random.default_rng(3)
    for b in (2, 3, 4, 5, 8):
        q = r.integers(-(1 << (b - 1)), 1 << (b - 1), 101).astype(np.int8)
        np.testing.assert_array_equal(pico.unpack_bits(pico.pack_bits(q, b), 101, b), q)


def test_v1_teacher_lossless_to_v2():
    _, t = pico.load(TEACHER)
    data = pico.write_v2(t, 256, {"w_ih": 4, "w_hh": 4, "head_w": 4, "b_ih": 32, "b_hh": 32, "head_b": 32})
    _, back = pico.parse(data)
    for k in t:
        np.testing.assert_allclose(back[k], t[k], rtol=0, atol=1e-6)


@pytest.mark.parametrize("path", [TEACHER, STUDENT])
def test_parser_rejects_malformed(path):
    data = open(path, "rb").read()
    bad = [data[: len(data) // 2], b"", data[:30], b"XXXX" + data[4:],
           data[:-1] + bytes([data[-1] ^ 1]), data[:100] + bytes([data[100] ^ 0x40]) + data[101:]]
    for b in bad:
        with pytest.raises(pico.PicoFormatError):
            pico.parse(b)
    # header lies about a tensor size but checksum recomputed -> still rejected by bounds checks
    hlen = struct.unpack_from("<I", data, 8)[0]
    hdr = data[12:12 + hlen].replace(b'"nbytes":', b'"nbytes":9', 1)
    if len(hdr) == hlen:
        body = data[:12] + hdr + data[12 + hlen:-32]
        with pytest.raises(pico.PicoFormatError):
            pico.parse(body + hashlib.sha256(body).digest())


def test_v2_rejects_malformed():
    data = pico.write_v2(_rand_tensors(4), 4, {"w_ih": 3, "w_hh": 3, "head_w": 3, "b_ih": 16, "b_hh": 16, "head_b": 16})
    for b in (data[:-9] + data[-8:], data[:20], b"PIC2" + bytes([3]) + data[5:], data + b"\0"):
        with pytest.raises(pico.PicoFormatError):
            pico.parse(b)
