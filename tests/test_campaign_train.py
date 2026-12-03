import json, os
import numpy as np
import torch
from ascent import pico, train


def test_fake_quant_matches_exporter():
    w = torch.randn(9, 13)
    for b in (2, 3, 4, 8):
        np.testing.assert_allclose(train.fq(w, b).detach().numpy(), pico.fake_quant(w.numpy(), b), atol=1e-7)


def test_student_forward_matches_numpy_runtime():
    from ascent.policy import GRUAgent
    m = train.Student(6)
    X = (torch.rand(3, 7, 55) > 0.7).float()
    out = m(X).detach().numpy()
    ag = GRUAgent(m.tensors()); ag.reset(3)
    for t in range(7):
        ag.step(X[:, t].numpy())
        np.testing.assert_allclose(ag.logits, out[:, t], atol=1e-5)


def test_tiny_training_and_budget(tmp_path):
    cfg = {"hidden": 4, "rounds": 2, "episodes_per_round": 16, "epochs": 1, "qat_from_round": 0, "dev_n": 8,
           "format": "v2", "budget_bytes": 512, "init": "random",
           "bits": {"w_ih": 3, "w_hh": 3, "head_w": 3, "b_ih": 16, "b_hh": 16, "head_b": 16}}
    out = str(tmp_path / "m.pico")
    blob, info = train.run_training(cfg, seed=0, out=out, log=lambda *a: None)
    assert len(blob) < 512 and os.path.getsize(out) == len(blob)
    pico.parse(blob)


def test_campaign_hash_deterministic():
    from ascent import campaign
    e = {"id": "x", "config": "configs/distillation/core.yaml", "seed": 0}
    assert campaign.run_hash(e) == campaign.run_hash(dict(e))
    assert campaign.run_hash(e) != campaign.run_hash({**e, "seed": 1})
