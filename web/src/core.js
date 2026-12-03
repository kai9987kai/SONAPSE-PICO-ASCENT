/* ASCENT browser core: PICO v1/v2 parsing (SHA-256 verified), GRU inference, GridWorld dynamics, ASCE filters.
 * Runs in browsers and in Node (tests/test_web_parity.py drives it through scripts/web_parity.js).
 * SPDX-License-Identifier: MIT */
(function (root) {
  "use strict";

  // ---------------------------------------------------------------- SHA-256 (sync, small)
  const K = new Uint32Array([0x428a2f98,0x71374491,0xb5c0fbcf,0xe9b5dba5,0x3956c25b,0x59f111f1,0x923f82a4,0xab1c5ed5,0xd807aa98,0x12835b01,0x243185be,0x550c7dc3,0x72be5d74,0x80deb1fe,0x9bdc06a7,0xc19bf174,0xe49b69c1,0xefbe4786,0x0fc19dc6,0x240ca1cc,0x2de92c6f,0x4a7484aa,0x5cb0a9dc,0x76f988da,0x983e5152,0xa831c66d,0xb00327c8,0xbf597fc7,0xc6e00bf3,0xd5a79147,0x06ca6351,0x14292967,0x27b70a85,0x2e1b2138,0x4d2c6dfc,0x53380d13,0x650a7354,0x766a0abb,0x81c2c92e,0x92722c85,0xa2bfe8a1,0xa81a664b,0xc24b8b70,0xc76c51a3,0xd192e819,0xd6990624,0xf40e3585,0x106aa070,0x19a4c116,0x1e376c08,0x2748774c,0x34b0bcb5,0x391c0cb3,0x4ed8aa4a,0x5b9cca4f,0x682e6ff3,0x748f82ee,0x78a5636f,0x84c87814,0x8cc70208,0x90befffa,0xa4506ceb,0xbef9a3f7,0xc67178f2]);
  function sha256(bytes) {
    const l = bytes.length, nb = ((l + 9 + 63) >> 6) << 6, m = new Uint8Array(nb);
    m.set(bytes); m[l] = 0x80;
    const bits = l * 8; for (let i = 0; i < 8; i++) m[nb - 1 - i] = Math.floor(bits / Math.pow(2, 8 * i)) & 255;
    const H = new Uint32Array([0x6a09e667,0xbb67ae85,0x3c6ef372,0xa54ff53a,0x510e527f,0x9b05688c,0x1f83d9ab,0x5be0cd19]);
    const w = new Uint32Array(64);
    const r = (x, n) => (x >>> n) | (x << (32 - n));
    for (let o = 0; o < nb; o += 64) {
      for (let i = 0; i < 16; i++) w[i] = (m[o+4*i]<<24)|(m[o+4*i+1]<<16)|(m[o+4*i+2]<<8)|m[o+4*i+3];
      for (let i = 16; i < 64; i++) {
        const s0 = r(w[i-15],7)^r(w[i-15],18)^(w[i-15]>>>3), s1 = r(w[i-2],17)^r(w[i-2],19)^(w[i-2]>>>10);
        w[i] = (w[i-16] + s0 + w[i-7] + s1) >>> 0;
      }
      let [a,b,c,d,e,f,g,h] = H;
      for (let i = 0; i < 64; i++) {
        const t1 = (h + (r(e,6)^r(e,11)^r(e,25)) + ((e&f)^(~e&g)) + K[i] + w[i]) >>> 0;
        const t2 = ((r(a,2)^r(a,13)^r(a,22)) + ((a&b)^(a&c)^(b&c))) >>> 0;
        h = g; g = f; f = e; e = (d + t1) >>> 0; d = c; c = b; b = a; a = (t1 + t2) >>> 0;
      }
      H[0]+=a; H[1]+=b; H[2]+=c; H[3]+=d; H[4]+=e; H[5]+=f; H[6]+=g; H[7]+=h;
    }
    const out = new Uint8Array(32);
    for (let i = 0; i < 8; i++) { out[4*i]=H[i]>>>24; out[4*i+1]=(H[i]>>>16)&255; out[4*i+2]=(H[i]>>>8)&255; out[4*i+3]=H[i]&255; }
    return out;
  }
  const hex = (b) => Array.from(b, (x) => x.toString(16).padStart(2, "0")).join("");

  // ---------------------------------------------------------------- f16
  function f16(u) {
    const s = (u & 0x8000) ? -1 : 1, e = (u >> 10) & 31, f = u & 1023;
    if (e === 0) return s * Math.pow(2, -14) * (f / 1024);
    if (e === 31) return f ? NaN : s * Infinity;
    return s * Math.pow(2, e - 15) * (1 + f / 1024);
  }

  // ---------------------------------------------------------------- PICO parsing
  const NAMES = ["w_ih", "w_hh", "b_ih", "b_hh", "head_w", "head_b"];
  function parsePico(bytes) {
    bytes = bytes instanceof Uint8Array ? bytes : new Uint8Array(bytes);
    const dv = new DataView(bytes.buffer, bytes.byteOffset, bytes.byteLength);
    const magic = String.fromCharCode(bytes[0], bytes[1], bytes[2], bytes[3]);
    const sha = hex(sha256(bytes));
    if (magic === "PICO") return parseV1(bytes, dv, sha);
    if (magic === "PIC2") return parseV2(bytes, dv, sha);
    throw new Error("bad magic");
  }
  function quantTensor(bytes, off, rows, cols, bits, scaleOff) {
    const n = rows * cols, w = new Float32Array(n);
    for (let r = 0; r < rows; r++) {
      const sc = f16(bytes[scaleOff + 2*r] | (bytes[scaleOff + 2*r + 1] << 8));
      for (let c = 0; c < cols; c++) {
        const idx = r * cols + c; let v = 0, bit = idx * bits;
        for (let b = 0; b < bits; b++, bit++) v |= ((bytes[off + (bit >> 3)] >> (bit & 7)) & 1) << b;
        if (v >= (1 << (bits - 1))) v -= (1 << bits);
        w[idx] = Math.fround(v * sc);
      }
    }
    return w;
  }
  function parseV1(bytes, dv, sha) {
    if (bytes.length < 44) throw new Error("file too small");
    if (dv.getUint16(4, true) !== 1) throw new Error("unsupported version");
    const hlen = dv.getUint32(8, true);
    if (hlen > 65536 || 12 + hlen > bytes.length - 32) throw new Error("bad header length");
    const body = sha256(bytes.subarray(0, bytes.length - 32));
    for (let i = 0; i < 32; i++) if (body[i] !== bytes[bytes.length - 32 + i]) throw new Error("checksum mismatch");
    const hdr = JSON.parse(new TextDecoder().decode(bytes.subarray(12, 12 + hlen)));
    const p0 = Math.ceil((12 + hlen) / 8) * 8, plen = bytes.length - 32 - p0, T = {};
    for (const t of hdr.tensors) {
      const [rows, cols] = t.shape, n = rows * cols;
      const per = { i8: 1, i4: 0.5, f16: 2, f32: 4 }[t.dtype];
      if (!per || t.nbytes !== Math.ceil(n * per) || t.offset < 0 || t.offset + t.nbytes > plen) throw new Error("bad tensor " + t.name);
      const o = p0 + t.offset; let w;
      if (t.dtype === "f32") { w = new Float32Array(n); for (let i = 0; i < n; i++) w[i] = dv.getFloat32(o + 4*i, true); }
      else if (t.dtype === "f16") { w = new Float32Array(n); for (let i = 0; i < n; i++) w[i] = f16(dv.getUint16(o + 2*i, true)); }
      else {
        if (!t.scale || t.scale.nbytes !== 2 * rows || t.scale.offset + t.scale.nbytes > plen) throw new Error("bad scale");
        w = quantTensor(bytes, o, rows, cols, t.dtype === "i8" ? 8 : 4, p0 + t.scale.offset);
      }
      T[t.name] = { rows, cols, w, dtype: t.dtype };
    }
    return finish(T, { format: "pico v1", bytes: bytes.length, sha256: sha, header: hdr });
  }
  function parseV2(bytes, dv, sha) {
    if (bytes.length < 24 || bytes[4] !== 2) throw new Error("unsupported version");
    const inDim = dv.getUint16(6, true), H = dv.getUint16(8, true), out = dv.getUint16(10, true), nt = bytes[12];
    if (nt !== 6) throw new Error("bad tensor count");
    const d = sha256(bytes.subarray(0, bytes.length - 8));
    for (let i = 0; i < 8; i++) if (d[i] !== bytes[bytes.length - 8 + i]) throw new Error("checksum mismatch");
    let off = 16 + 6 * nt; const T = {};
    for (let k = 0; k < nt; k++) {
      const b = 16 + 6 * k, code = bytes[b + 1], rows = dv.getUint16(b + 2, true), cols = dv.getUint16(b + 4, true), n = rows * cols;
      let w;
      if (code === 32) { w = new Float32Array(n); for (let i = 0; i < n; i++) w[i] = dv.getFloat32(off + 4*i, true); off += 4 * n; }
      else if (code === 16) { w = new Float32Array(n); for (let i = 0; i < n; i++) w[i] = f16(dv.getUint16(off + 2*i, true)); off += 2 * n; }
      else { w = quantTensor(bytes, off + 2 * rows, rows, cols, code, off); off += 2 * rows + Math.ceil(n * code / 8); }
      T[NAMES[bytes[b]]] = { rows, cols, w, dtype: code };
    }
    if (off !== bytes.length - 8) throw new Error("trailing bytes");
    return finish(T, { format: "pico v2", bytes: bytes.length, sha256: sha, header: { model: { in_dim: inDim, hidden: H, out_dim: out } } });
  }
  function finish(T, meta) {
    for (const n of NAMES) if (!T[n]) throw new Error("missing tensor " + n);
    const H = T.w_hh.cols;
    let params = 0; for (const n of NAMES) params += T[n].w.length;
    return Object.assign(meta, { T, H, params });
  }

  // ---------------------------------------------------------------- GRU
  const sig = (x) => 1 / (1 + Math.exp(-x));
  class GRU {
    constructor(model) { this.m = model; this.H = model.H; this.reset(); }
    reset() { this.h = new Float32Array(this.H); this.logits = new Float32Array(4); }
    step(x) {
      const T = this.m.T, H = this.H, gi = new Float64Array(3 * H), gh = new Float64Array(3 * H);
      for (let r = 0; r < 3 * H; r++) {
        let a = 0; const o = r * T.w_ih.cols;
        for (let c = 0; c < T.w_ih.cols; c++) a += T.w_ih.w[o + c] * x[c];
        gi[r] = Math.fround(a + T.b_ih.w[r]);
        let b = 0; const p = r * H;
        for (let c = 0; c < H; c++) b += T.w_hh.w[p + c] * this.h[c];
        gh[r] = Math.fround(b + T.b_hh.w[r]);
      }
      const hn = new Float32Array(H);
      for (let i = 0; i < H; i++) {
        const r = sig(gi[i] + gh[i]), z = sig(gi[H + i] + gh[H + i]);
        const n = Math.tanh(gi[2*H + i] + r * gh[2*H + i]);
        hn[i] = (1 - z) * n + z * this.h[i];
      }
      this.h = hn;
      let best = 0;
      for (let k = 0; k < 4; k++) {
        let a = 0; for (let c = 0; c < H; c++) a += T.head_w.w[k * H + c] * hn[c];
        this.logits[k] = a + T.head_b.w[k];
        if (this.logits[k] > this.logits[best]) best = k;
      }
      return best;
    }
  }

  // ---------------------------------------------------------------- GridWorld (dynamics identical to Python; layouts come from Python)
  const ACT = [[-1, 0], [1, 0], [0, -1], [0, 1]];
  class Grid {
    constructor(layout, maxSteps) {
      this.size = layout.size; this.walls = layout.walls.map((r) => r.slice());
      this.pos = layout.start.slice(); this.res = new Set(layout.res.map((p) => p[0] * 100 + p[1]));
      this.nRes = this.res.size; this.t = 0; this.lastA = -1; this.got = 0; this.collected = 0;
      this.maxSteps = maxSteps || layout.max_steps || 60;
    }
    cleanMap() {
      const o = new Float32Array(50), s = this.size;
      for (let i = 0; i < 5; i++) for (let j = 0; j < 5; j++) {
        const y = this.pos[0] + i - 2, x = this.pos[1] + j - 2;
        if (y >= 0 && y < s && x >= 0 && x < s) { o[i*5+j] = this.walls[y][x] ? 1 : 0; o[25 + i*5+j] = this.res.has(y*100+x) ? 1 : 0; }
        else o[i*5+j] = 1;
      }
      return o;
    }
    obs(noiseP, rng) {
      const o = this.cleanMap(), x = new Float32Array(55);
      for (let i = 0; i < 50; i++) x[i] = (noiseP > 0 && rng() < noiseP) ? 1 - o[i] : o[i];
      if (this.lastA >= 0) x[50 + this.lastA] = 1;
      x[54] = this.got;
      return x;
    }
    step(a) {
      const ny = this.pos[0] + ACT[a][0], nx = this.pos[1] + ACT[a][1];
      if (!this.walls[ny][nx]) this.pos = [ny, nx];
      this.got = 0;
      const k = this.pos[0] * 100 + this.pos[1];
      if (this.res.has(k)) { this.res.delete(k); this.got = 1; this.collected++; }
      this.t++; this.lastA = a;
    }
    get success() { return this.res.size === 0; }
    get done() { return this.success || this.t >= this.maxSteps; }
  }
  function mulberry32(a) { return function () { a |= 0; a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }

  // ---------------------------------------------------------------- filters
  function lastAction(x) { for (let a = 0; a < 4; a++) if (x[50 + a] > 0.5) return a; return -1; }
  class OriginalGate {   // re-implementation of the invariant-gated consensus algorithm (see filters.py)
    constructor() { this.name = "asce_original"; this.stateBytes = 4112; this.reset(); }
    reset() { this.cells = new Map(); this.y = 64; this.x = 64; this.noisy = false; this.corrections = 0; }
    cell(y, x) { const k = y * 128 + x; let c = this.cells.get(k); if (!c) { c = { ws: 0, wc: 0, rs: 0, rc: 0, vis: false }; this.cells.set(k, c); } return c; }
    apply(x) {
      const a = lastAction(x);
      if (a >= 0) { const ny = this.y + ACT[a][0], nx = this.x + ACT[a][1], c = this.cells.get(ny * 128 + nx);
        if (!(c && c.wc > 0 && 2 * c.ws >= c.wc)) { this.y = ny; this.x = nx; } }
      const C = []; for (let i = 0; i < 25; i++) C.push(this.cell(this.y + Math.floor(i / 5) - 2, this.x + (i % 5) - 2));
      C[12].vis = true;
      if (x[12] > 0.5 || x[37] > 0.5) this.noisy = true;
      if (!this.noisy) for (let i = 0; i < 25; i++) {
        const c = C[i], ow = x[i] > 0.5 ? 1 : 0, orr = x[25 + i] > 0.5 ? 1 : 0;
        if (c.wc >= 1 && ow !== (2 * c.ws >= c.wc ? 1 : 0)) this.noisy = true;
        if (!c.vis && c.rc >= 1 && orr !== (2 * c.rs >= c.rc ? 1 : 0)) this.noisy = true;
      }
      for (let i = 0; i < 25; i++) { const c = C[i];
        if (i === 12) { c.ws = 0; c.wc = 100; c.rs = 0; c.rc = 100; continue; }
        c.ws += x[i] > 0.5 ? 1 : 0; c.wc++;
        if (c.vis) { c.rs = 0; c.rc = 100; } else { c.rs += x[25 + i] > 0.5 ? 1 : 0; c.rc++; } }
      if (!this.noisy) return { x, gate: false };
      const y = Float32Array.from(x);
      for (let i = 0; i < 25; i++) { const c = C[i];
        const wall = i !== 12 && 2 * c.ws >= c.wc, res = i !== 12 && !c.vis && !wall && c.rs >= 2 && 20 * c.rs >= 7 * c.rc;
        y[i] = wall ? 1 : 0; y[25 + i] = res ? 1 : 0; }
      for (let i = 0; i < 50; i++) if (y[i] !== x[i]) this.corrections++;
      return { x: y, gate: true };
    }
  }
  class CompactGate {    // torus gate with saturating counters (see filters.py CompactGate)
    constructor(T, wb, rb, name) { this.T = T; this.wb = wb; this.rb = rb; this.name = name;
      const wall = wb === 1 ? 2 : 2 * wb; this.stateBytes = Math.ceil(T * T * (wall + 2 * rb + 1) / 8) + 4; this.reset(); }
    reset() { const n = this.T * this.T; this.ws = new Int16Array(n); this.wc = new Int16Array(n); this.rs = new Int16Array(n); this.rc = new Int16Array(n); this.vis = new Uint8Array(n); this.y = 0; this.x = 0; this.noisy = false; this.corrections = 0; }
    idx(y, x) { const T = this.T; return (((y % T) + T) % T) * T + (((x % T) + T) % T); }
    belief(i) { if (this.vis[i]) return 0; if (this.wb === 1) return this.wc[i] > 0 && this.ws[i] > 0 ? 1 : 0; return this.wc[i] > 0 && 2 * this.ws[i] >= this.wc[i] ? 1 : 0; }
    static halve(s, c, cap, num, den) { if (c < cap) return [s, c]; const above = s * den >= c * num; return [above ? (s + 1) >> 1 : s >> 1, (c + 1) >> 1]; }
    apply(x) {
      const a = lastAction(x), T = this.T;
      if (a >= 0) { const ny = (this.y + ACT[a][0] + T) % T, nx = (this.x + ACT[a][1] + T) % T; if (!this.belief(this.idx(ny, nx))) { this.y = ny; this.x = nx; } }
      const I = []; for (let i = 0; i < 25; i++) I.push(this.idx(this.y + Math.floor(i / 5) - 2, this.x + (i % 5) - 2));
      this.vis[I[12]] = 1;
      if (x[12] > 0.5 || x[37] > 0.5) this.noisy = true;
      if (!this.noisy) for (let i = 0; i < 25; i++) { const c = I[i], ow = x[i] > 0.5 ? 1 : 0, orr = x[25 + i] > 0.5 ? 1 : 0;
        if ((this.vis[c] || this.wc[c] >= 1) && ow !== this.belief(c)) this.noisy = true;
        if (this.rb > 0 && !this.vis[c] && this.rc[c] >= 1 && orr !== (2 * this.rs[c] >= this.rc[c] ? 1 : 0)) this.noisy = true; }
      for (let i = 0; i < 25; i++) { const c = I[i], ow = x[i] > 0.5 ? 1 : 0, orr = x[25 + i] > 0.5 ? 1 : 0;
        if (this.wb === 1) { this.ws[c] = ow; this.wc[c] = 1; }
        else { let [s, n] = CompactGate.halve(this.ws[c], this.wc[c], (1 << this.wb) - 1, 1, 2); this.ws[c] = s + ow; this.wc[c] = n + 1; }
        if (this.rb > 0) { let [s, n] = CompactGate.halve(this.rs[c], this.rc[c], (1 << this.rb) - 1, 7, 20);
          if (this.vis[c]) { s = 0; n = 0; } else { s += orr; n += 1; } this.rs[c] = s; this.rc[c] = n; } }
      if (!this.noisy) return { x, gate: false };
      const y = Float32Array.from(x);
      for (let i = 0; i < 25; i++) { const c = I[i]; let wall = this.belief(c);
        let res = this.rb > 0 ? (this.rs[c] >= 2 && 20 * this.rs[c] >= 7 * this.rc[c]) : x[25 + i] > 0.5;
        res = res && !this.vis[c] && !wall; if (i === 12) { wall = 0; res = false; }
        y[i] = wall ? 1 : 0; y[25 + i] = res ? 1 : 0; }
      for (let i = 0; i < 50; i++) if (y[i] !== x[i]) this.corrections++;
      return { x: y, gate: true };
    }
  }
  const FILTERS = {
    none: () => null, asce_original: () => new OriginalGate(),
    asce_c548: () => new CompactGate(16, 4, 4, "asce_c548"), asce_c420: () => new CompactGate(16, 3, 3, "asce_c420"),
    asce_c292: () => new CompactGate(16, 2, 2, "asce_c292"), asce_c164: () => new CompactGate(16, 2, 0, "asce_c164"),
    asce_c100: () => new CompactGate(16, 1, 0, "asce_c100"),
  };

  root.AscentCore = { sha256, hex, f16, parsePico, GRU, Grid, mulberry32, OriginalGate, CompactGate, FILTERS, ACT };
  if (typeof module !== "undefined") module.exports = root.AscentCore;
})(typeof window !== "undefined" ? window : globalThis);
