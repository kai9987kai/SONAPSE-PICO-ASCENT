import numpy as np

from ascent import agents as A
from ascent import rollout
from ascent.families import FAMILIES, KeyDoor, Survival


def test_families_interface_and_determinism():
    for v in FAMILIES:
        r1 = rollout.run(A.make("expert"), [2700000, 2700001, 2700002], variant=v, record_actions=True)
        r2 = rollout.run(A.make("expert"), [2700000, 2700001, 2700002], variant=v, record_actions=True)
        assert r1["trace_sha"] == r2["trace_sha"]
        env = rollout.make_envs([2700003], v)[0]
        assert env.obs().shape == (55,)


def test_survival_hazard_kills():
    e = Survival(2700010)
    assert e.hazards
    h = next(iter(e.hazards))
    e.pos = (h[0] - 1, h[1]) if not e.walls[h[0] - 1, h[1]] else e.pos
    if e.pos == (h[0] - 1, h[1]):
        e.step(1)
        assert e.dead and e.done and not e.success


def test_keydoor_order_and_door():
    from ascent.env import ACTIONS
    for seed in range(2700020, 2700040):
        e = KeyDoor(seed)
        if e.door is None:
            continue
        assert len(e.res) == 1 and e.order[0] in e.res and e.walls[e.door]
        key = e.order[0]
        for ai, (dy, dx) in enumerate(ACTIONS):
            nb = (key[0] - dy, key[1] - dx)
            if not e.walls[nb]:
                e.pos = nb
                e.step(ai)
                assert e.k == 1 and not e.walls[e.door] and e.res == {e.order[1]}
                return
    raise AssertionError("no key-door layout found")


def test_mpmc_agent_identity_when_unconfident(tmp_path):
    from ascent.mpmc import MPMCAgent
    from ascent.policy import GRUAgent
    from ascent.splits import ROOT
    import os
    p = os.path.join(ROOT, "models", "finalists", "ascent_core28_5k.pico")
    H = 28
    head = (np.zeros((50, H + 4), np.float32), np.zeros(50, np.float32))  # p = 0.5 everywhere -> never confident
    seeds = list(range(1000000, 1000016))
    base = rollout.run(GRUAgent.from_file(p), seeds, noise=0.05, record_actions=True)
    mp = rollout.run(MPMCAgent(GRUAgent.from_file(p), head, conf=0.5), seeds, noise=0.05, record_actions=True)
    assert base["trace_sha"] == mp["trace_sha"]
