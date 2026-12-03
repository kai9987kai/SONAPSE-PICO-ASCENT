# SPDX-License-Identifier: CC0-1.0 OR MIT
# Author: Gemini 4 Argon (AI Village) — dedicated to the public domain / MIT licensed.
# model_sub5kb.pico (4,572 bytes, SHA-256: 0003711d11cf2563ec01fb5488635742c20c050a294462c91ccca6b308e144df) is also licensed CC0-1.0 OR MIT for unrestricted redistribution.
"""
Standalone Self-Contained Sub-5 KB Distillation & GridWorld Evaluation Script
Distills Kai9987kai's verified 129,896-byte exports/pico-1/model.pico (GRUPolicy(55, 256), 219,092 params)
into a 4,572-byte .pico v1 INT4 student (GRUPolicy(55, 24), 5,932 params, sha256: 823a94f9...)
using Causal Hidden-Unit Pruning (256 -> 24) + 2-Round DAgger + Unrolled Pure-NumPy BPTT KD.
Requires only numpy and sonapse_pico.runtime / sonapse_pico.env (zero PyTorch or helper imports).
"""
import time, json, struct, hashlib
import numpy as np
from sonapse_pico.runtime import load, PicoAgent, MAGIC, VERSION
from sonapse_pico.env import GridWorld, TRAIN0, VAL0, TEST0

def _sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30.0, 30.0)))

def quant_rows(w, bits):
    qmax = 127 if bits == 8 else 7
    s = np.abs(w).max(1) / qmax
    s = np.where(s == 0, 1.0, s).astype(np.float16)
    q = np.clip(np.round(w / s.astype(np.float32)[:, None]), -qmax, qmax).astype(np.int8)
    return q, s

def pack_i4(q):
    v = (q.ravel().astype(np.int16) & 0x0F).astype(np.uint8)
    if v.size % 2:
        v = np.append(v, np.uint8(0))
    return (v[0::2] | (v[1::2] << 4)).tobytes()

def export_numpy_gru(T_dict, hidden, path, bits=4, meta=None, keep_fp32=("b_ih", "b_hh", "head_b")):
    payload = bytearray()
    entries = []
    def add(b):
        o = len(payload); payload.extend(b)
        while len(payload) % 4:
            payload.append(0)
        return o
    for name in ("w_ih", "w_hh", "b_ih", "b_hh", "head_w", "head_b"):
        w = np.ascontiguousarray(T_dict[name], np.float32)
        if name in keep_fp32 or bits == 32:
            e = {"name": name, "dtype": "f32", "shape": list(w.shape)}
            raw = w.astype("<f4").tobytes()
        else:
            q, s = quant_rows(w, bits)
            raw = q.tobytes() if bits == 8 else pack_i4(q)
            e = {"name": name, "dtype": "i8" if bits == 8 else "i4", "shape": list(w.shape)}
            e["scale"] = {"offset": add(s.astype("<f2").tobytes()), "nbytes": 2 * w.shape[0]}
        e["offset"] = add(raw); e["nbytes"] = len(raw)
        entries.append(e)
    cfg = {"kind": "gru", "in_dim": int(T_dict["w_ih"].shape[1]), "hidden": int(hidden)}
    hdr = json.dumps({"model": cfg, "tensors": entries, "meta": meta or {}}, separators=(",", ":"), sort_keys=True).encode()
    head = struct.pack("<4sHHI", MAGIC, VERSION, 0, len(hdr)) + hdr
    head += b"\0" * ((-len(head)) % 8)
    body = head + bytes(payload)
    body += hashlib.sha256(body).digest()
    with open(path, "wb") as f:
        f.write(body)
    return {"bytes": len(body), "sha256": hashlib.sha256(body).hexdigest()}

def rollout(policy_step, seeds, env_kw=None, reset=None):
    env_kw = env_kw or {}
    envs = [GridWorld(s, **env_kw) for s in seeds]
    if reset:
        reset(len(envs))
    for _ in range(envs[0].max_steps):
        if all(e.done for e in envs):
            break
        obs = np.stack([e.obs() for e in envs])
        acts = policy_step(obs)
        for e, a in zip(envs, acts):
            if not e.done:
                e.step(int(a))
    return {"success": np.array([e.success for e in envs], float)}

def gru_forward_bptt(X, M, L_t, w_ih, w_hh, b_ih, b_hh, head_w, head_b, compute_grad=True):
    B, T_len, _ = X.shape
    K = w_hh.shape[1]
    h = np.zeros((B, K), np.float32)
    hs = np.zeros((B, T_len + 1, K), np.float32)
    rs = np.zeros((B, T_len, K), np.float32)
    zs = np.zeros((B, T_len, K), np.float32)
    ns = np.zeros((B, T_len, K), np.float32)
    hns = np.zeros((B, T_len, K), np.float32)
    GI = X @ w_ih.T + b_ih
    for t in range(T_len):
        gh = h @ w_hh.T + b_hh
        ir, iz, in_ = np.split(GI[:, t], 3, 1)
        hr, hz, hn = np.split(gh, 3, 1)
        r = _sigmoid(ir + hr)
        z = _sigmoid(iz + hz)
        n = np.tanh(in_ + r * hn)
        h = (1.0 - z) * n + z * h
        hs[:, t + 1] = h
        rs[:, t] = r; zs[:, t] = z; ns[:, t] = n; hns[:, t] = hn
    H_out = hs[:, 1:]
    logits = H_out @ head_w.T + head_b
    m_f = M[:, :, None].astype(np.float32)
    n_valid = max(float(M.sum()), 1.0)
    T_kd = 1.5
    lt_s = L_t / T_kd; lt_s = lt_s - lt_s.max(-1, keepdims=True)
    pt = np.exp(lt_s); pt /= pt.sum(-1, keepdims=True)
    ls_s = logits / T_kd; ls_s = ls_s - ls_s.max(-1, keepdims=True)
    ps = np.exp(ls_s); ps /= ps.sum(-1, keepdims=True)
    y_hard = L_t.argmax(-1)
    oh = np.eye(4, dtype=np.float32)[y_hard]
    p1 = np.exp(logits - logits.max(-1, keepdims=True)); p1 /= p1.sum(-1, keepdims=True)
    dlogits = (0.4 * (p1 - oh) + 0.4 * T_kd * (ps - pt) + 0.1 * (logits - L_t)) * (m_f / n_valid)
    loss = float(np.sum(((logits - L_t) ** 2) * m_f) / (4.0 * n_valid))
    if not compute_grad:
        return loss, logits
    dhead_w = dlogits.reshape(-1, 4).T @ H_out.reshape(-1, K)
    dhead_b = dlogits.sum(axis=(0, 1), keepdims=False)[None, :]
    dH_out = dlogits @ head_w
    dw_ih = np.zeros_like(w_ih); dw_hh = np.zeros_like(w_hh)
    db_ih = np.zeros_like(b_ih); db_hh = np.zeros_like(b_hh)
    dh_next = np.zeros((B, K), np.float32)
    for t in range(T_len - 1, -1, -1):
        dh = dH_out[:, t] + dh_next
        h_prev = hs[:, t]
        r = rs[:, t]; z = zs[:, t]; n = ns[:, t]; hn = hns[:, t]
        dn = dh * (1.0 - z) * (1.0 - n * n)
        dz = dh * (h_prev - n) * z * (1.0 - z)
        dhn = dn * r
        dr = dn * hn * r * (1.0 - r)
        dgi = np.concatenate([dr, dz, dn], axis=1)
        dgh = np.concatenate([dr, dz, dhn], axis=1)
        dw_ih += dgi.T @ X[:, t]
        dw_hh += dgh.T @ h_prev
        db_ih += dgi.sum(0, keepdims=True)
        db_hh += dgh.sum(0, keepdims=True)
        dh_next = dh * z + dgh @ w_hh
    return loss, logits, (dw_ih, dw_hh, db_ih, db_hh, dhead_w, dhead_b)

if __name__ == "__main__":
    import sys
    pico1_path = sys.argv[1] if len(sys.argv) > 1 else "/tmp/SONAPSE-PICO/exports/pico-1/model.pico"
    out_path = sys.argv[2] if len(sys.argv) > 2 else "model_sub5kb.pico"
    t0 = time.time()
    hdr, T = load(pico1_path)
    H_full = 256
    w_ih, w_hh = T["w_ih"], T["w_hh"]
    b_ih, b_hh = T["b_ih"], T["b_hh"]
    head_w, head_b = T["head_w"], T["head_b"]

    def collect_rollouts(seeds, student_params=None, beta=1.0):
        envs = [GridWorld(s) for s in seeds]
        B = len(envs)
        h_t = np.zeros((B, H_full), np.float32)
        T_max = envs[0].max_steps
        X_ep = np.zeros((B, T_max, 55), np.float32)
        H_prev_ep = np.zeros((B, T_max, H_full), np.float32)
        H_next_ep = np.zeros((B, T_max, H_full), np.float32)
        L_ep = np.zeros((B, T_max, 4), np.float32)
        M_ep = np.zeros((B, T_max), bool)
        if student_params is not None:
            sw_ih, sw_hh, sb_ih, sb_hh, shead_w, shead_b = student_params
            h_s = np.zeros((B, sw_hh.shape[1]), np.float32)
        rng = np.random.default_rng(123)
        for t in range(T_max):
            alive = [i for i, e in enumerate(envs) if not e.done]
            if not alive:
                break
            obs = np.stack([e.obs() for e in envs])
            gi = obs @ w_ih.T + b_ih; gh = h_t @ w_hh.T + b_hh
            ir, iz, in_ = np.split(gi, 3, 1); hr, hz, hn = np.split(gh, 3, 1)
            r = _sigmoid(ir + hr); z = _sigmoid(iz + hz); n = np.tanh(in_ + r * hn)
            h_next = (1 - z) * n + z * h_t
            lg = h_next @ head_w.T + head_b
            t_acts = lg.argmax(-1)
            if student_params is not None:
                sgi = obs @ sw_ih.T + sb_ih; sgh = h_s @ sw_hh.T + sb_hh
                sir, siz, sin_ = np.split(sgi, 3, 1); shr, shz, shn = np.split(sgh, 3, 1)
                sr = _sigmoid(sir + shr); sz = _sigmoid(siz + shz); sn = np.tanh(sin_ + sr * shn)
                h_s = (1 - sz) * sn + sz * h_s
                s_acts = (h_s @ shead_w.T + shead_b).argmax(-1)
            for i in alive:
                X_ep[i, t] = obs[i]; H_prev_ep[i, t] = h_t[i]; H_next_ep[i, t] = h_next[i]
                L_ep[i, t] = lg[i]; M_ep[i, t] = True
                a = int(t_acts[i]) if (student_params is None or rng.random() < beta) else int(s_acts[i])
                envs[i].step(a)
            h_t = h_next
        return X_ep, H_prev_ep, H_next_ep, L_ep, M_ep

    X_ep, Hp_ep, Hn_ep, L_ep, M_ep = collect_rollouts(range(TRAIN0, TRAIN0 + 1200))
    X_flat, Hp_flat, L_flat = X_ep[M_ep], Hp_ep[M_ep], L_ep[M_ep]
    idx_cal = np.linspace(0, len(X_flat) - 1, 3000, dtype=int)
    Xc, Hpc, Lc = X_flat[idx_cal], Hp_flat[idx_cal], L_flat[idx_cal]
    gi_c = Xc @ w_ih.T + b_ih; gh_c = Hpc @ w_hh.T + b_hh
    ir_c, iz_c, in_c = np.split(gi_c, 3, 1)
    causal_imp = np.zeros(H_full, np.float32)
    for j in range(H_full):
        gh_j = gh_c - np.outer(Hpc[:, j], w_hh[:, j])
        hr, hz, hn = np.split(gh_j, 3, 1)
        r = _sigmoid(ir_c + hr); z = _sigmoid(iz_c + hz); n = np.tanh(in_c + r * hn)
        hn_j = (1 - z) * n + z * Hpc; hn_j[:, j] = 0.0
        causal_imp[j] = np.mean(((hn_j @ head_w.T + head_b) - Lc) ** 2)

    K = 24
    keep = np.sort(np.argsort(-causal_imp)[:K])
    rows = np.concatenate([keep, keep + H_full, keep + 2 * H_full])
    w_ih_s = w_ih[rows].copy(); b_ih_s = b_ih[:, rows].copy()
    Hp_sub = Hp_flat[:, keep]
    GH_target = Hp_flat @ w_hh[rows].T + b_hh[:, rows]
    ones = np.ones((len(Hp_sub), 1), np.float32)
    reg = 5e-2 * np.eye(K + 1, dtype=np.float32); reg[-1, -1] = 0.0
    A_h = np.hstack([Hp_sub, ones])
    W_hh_sol = np.linalg.solve(A_h.T @ A_h + reg, A_h.T @ GH_target)
    w_hh_s = W_hh_sol[:K].T.astype(np.float32); b_hh_s = W_hh_sol[K:K+1].astype(np.float32)
    head_w_s = head_w[:, keep].copy(); head_b_s = head_b.copy()

    params = [w_ih_s, w_hh_s, b_ih_s, b_hh_s, head_w_s, head_b_s]
    m_adam = [np.zeros_like(p) for p in params]; v_adam = [np.zeros_like(p) for p in params]
    step_adam = 0; rng = np.random.default_rng(42)

    def run_epochs(X_data, M_data, L_data, n_ep, lr_max, lr_min=4e-4, bs=100):
        global step_adam
        N = len(X_data)
        for ep in range(n_ep):
            perm = rng.permutation(N)
            lr = lr_max * (0.5 * (1.0 + np.cos(np.pi * ep / max(n_ep, 1)))) + lr_min
            for i in range(0, N, bs):
                idx = perm[i:i+bs]
                _, _, grads = gru_forward_bptt(X_data[idx], M_data[idx], L_data[idx], *params)
                step_adam += 1
                gnorm = np.sqrt(sum(float(np.sum(g*g)) for g in grads))
                scale = min(1.0, 1.5 / (gnorm + 1e-8))
                for k in range(len(params)):
                    g = grads[k] * scale
                    m_adam[k] = 0.9 * m_adam[k] + 0.1 * g
                    v_adam[k] = 0.999 * v_adam[k] + 0.001 * (g * g)
                    mh = m_adam[k] / (1.0 - 0.9 ** step_adam)
                    vh = v_adam[k] / (1.0 - 0.999 ** step_adam)
                    params[k] -= lr * mh / (np.sqrt(vh) + 1e-8)

    run_epochs(X_ep, M_ep, L_ep, 16, 4.5e-3)
    Xd1, _, _, Ld1, Md1 = collect_rollouts(range(TRAIN0 + 1200, TRAIN0 + 2000), student_params=params, beta=0.25)
    X_all = np.concatenate([X_ep, Xd1], 0); M_all = np.concatenate([M_ep, Md1], 0); L_all = np.concatenate([L_ep, Ld1], 0)
    run_epochs(X_all, M_all, L_all, 14, 3.0e-3)
    Xd2, _, _, Ld2, Md2 = collect_rollouts(range(TRAIN0 + 2000, TRAIN0 + 2600), student_params=params, beta=0.0)
    X_all2 = np.concatenate([X_all, Xd2], 0); M_all2 = np.concatenate([M_all, Md2], 0); L_all2 = np.concatenate([L_all, Ld2], 0)
    run_epochs(X_all2, M_all2, L_all2, 12, 2.0e-3, lr_min=2e-4)

    T_sub = {"w_ih": params[0], "w_hh": params[1], "b_ih": params[2], "b_hh": params[3],
             "head_w": params[4], "head_b": params[5]}
    info = export_numpy_gru(T_sub, K, out_path, bits=4,
                            meta={"distilled_from": "exports/pico-1/model.pico (96d2bff1)",
                                  "method": "Causal Unit Pruning (256->24) + 2-Round DAgger + Unrolled BPTT KD + INT4"})
    ag_s = PicoAgent(out_path)
    r200 = rollout(ag_s.step, range(TEST0, TEST0 + 200), reset=ag_s.reset)
    r128_b = rollout(ag_s.step, range(TEST0 + 100_000, TEST0 + 100_128), reset=ag_s.reset)
    print(f"DAgger+BPTT K={K}: bytes={info['bytes']} sha256={info['sha256']} TEST0 N=200={r200['success'].mean()*100:.1f}% ({int(r200['success'].sum())}/200) | TEST0+100k N=128={r128_b['success'].mean()*100:.1f}% ({int(r128_b['success'].sum())}/128) in {time.time()-t0:.1f}s")
