/* ASCENT lab UI. All agent behaviour comes from AscentCore running real .pico checkpoints. */
(function () {
  "use strict";
  const C = window.AscentCore, D = window.ASCENT_DATA;
  const $ = (s) => document.querySelector(s);
  const b64 = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0));
  const models = [];
  for (const m of D.models) {
    try { const p = C.parsePico(b64(m.b64)); p.label = m.label; p.note = m.note || ""; models.push(p); }
    catch (e) { console.error("embedded model failed", m.label, e); }
  }
  const state = { a: null, b: null, frames: [], playing: false, timer: null, history: [] };

  // ---------------------------------------------------------------- controls
  function fillSelect(sel, items, val) {
    sel.innerHTML = ""; items.forEach(([v, t]) => { const o = document.createElement("option"); o.value = v; o.textContent = t; sel.appendChild(o); });
    if (val !== undefined) sel.value = val;
  }
  function modelOptions() { return models.map((m, i) => [String(i), `${m.label} · ${m.bytes.toLocaleString()} B`]); }
  const filterOpts = [["none", "No filter (raw observations)"], ["asce_original", "Original gate · 4,112 B state"],
    ["asce_c548", "Compact gate · 548 B"], ["asce_c420", "Compact gate · 420 B"], ["asce_c292", "Compact gate · 292 B"],
    ["asce_c164", "Compact gate · 164 B"], ["asce_c100", "Compact gate · 100 B"]];
  function refreshSelects() {
    fillSelect($("#modelA"), modelOptions(), $("#modelA").value || String(D.defaultA ?? 0));
    fillSelect($("#modelB"), [["-1", "None"]].concat(modelOptions()), $("#modelB").value || String(D.defaultB ?? -1));
  }
  refreshSelects();
  fillSelect($("#filter"), filterOpts, "none");
  fillSelect($("#layout"), D.layouts.map((l, i) => [String(i), `Layout ${l.seed}`]), "0");

  // ---------------------------------------------------------------- run state
  function newRun(modelIdx, seedOffset) {
    const m = models[modelIdx]; const lay = D.layouts[+$("#layout").value];
    const fname = $("#filter").value;
    return { m, grid: new C.Grid(lay), pol: new C.GRU(m), filt: C.FILTERS[fname](), fname,
      rng: C.mulberry32(lay.seed * 2654435761 >>> 0), last: null, gateOn: false };
  }
  function reset() {
    stop();
    state.a = newRun(+$("#modelA").value);
    state.b = +$("#modelB").value >= 0 ? newRun(+$("#modelB").value) : null;
    state.frames = [snapshot()];
    $("#scrub").max = 0; $("#scrub").value = 0;
    render();
  }
  function stepRun(r) {
    if (r.grid.done) return;
    const p = +$("#noise").value / 100;
    const raw = r.grid.obs(p, r.rng);
    let x = raw, gate = false;
    if (r.filt) { const o = r.filt.apply(raw); x = o.x; gate = o.gate; }
    const a = r.pol.step(x);
    r.last = { raw, x, gate, a, logits: Array.from(r.pol.logits), h: Array.from(r.pol.h) };
    r.gateOn = r.gateOn || gate;
    r.grid.step(a);
  }
  function snapshot() {
    const s = (r) => r && { pos: r.grid.pos.slice(), res: Array.from(r.grid.res), t: r.grid.t, collected: r.grid.collected,
      last: r.last, done: r.grid.done, success: r.grid.success, corrections: r.filt ? r.filt.corrections : 0, gateOn: r.gateOn };
    return { a: s(state.a), b: s(state.b) };
  }
  function step() {
    stepRun(state.a); if (state.b) stepRun(state.b);
    state.frames.push(snapshot());
    $("#scrub").max = state.frames.length - 1; $("#scrub").value = state.frames.length - 1;
    render();
    if (state.a.grid.done && (!state.b || state.b.grid.done)) stop();
  }
  function play() {
    if (state.playing) { stop(); return; }
    state.playing = true; $("#play").textContent = "Pause";
    const tick = () => { if (!state.playing) return; step(); state.timer = setTimeout(tick, +$("#speed").value); };
    tick();
  }
  function stop() { state.playing = false; clearTimeout(state.timer); $("#play").textContent = "Play"; }

  // ---------------------------------------------------------------- drawing
  const COL = { paper: "#E9EEF2", ink: "#18222D", wall: "#3A4652", floor: "#F7F9FB", res: "#D9A21B", agent: "#2B6F8F", copper: "#B5652B", brick: "#A63D40", grid: "#CBD5DE" };
  function drawWorld(cv, run, fr) {
    const ctx = cv.getContext("2d"), lay = D.layouts[+$("#layout").value], s = lay.size;
    const W = cv.width, cs = W / s;
    ctx.fillStyle = COL.paper; ctx.fillRect(0, 0, W, W);
    for (let y = 0; y < s; y++) for (let x = 0; x < s; x++) {
      ctx.fillStyle = run.grid.walls[y][x] ? COL.wall : COL.floor;
      ctx.fillRect(x * cs + 1, y * cs + 1, cs - 2, cs - 2);
    }
    for (const k of fr.res) { const y = Math.floor(k / 100), x = k % 100;
      ctx.fillStyle = COL.res; ctx.beginPath(); ctx.arc(x * cs + cs / 2, y * cs + cs / 2, cs * 0.22, 0, 7); ctx.fill(); }
    const [py, px] = fr.pos;
    ctx.strokeStyle = COL.copper; ctx.setLineDash([4, 3]); ctx.lineWidth = 2;
    ctx.strokeRect((px - 2) * cs, (py - 2) * cs, 5 * cs, 5 * cs); ctx.setLineDash([]);
    ctx.fillStyle = COL.agent; ctx.beginPath(); ctx.arc(px * cs + cs / 2, py * cs + cs / 2, cs * 0.32, 0, 7); ctx.fill();
  }
  function drawView(el, vec, ref) {
    el.innerHTML = "";
    for (let i = 0; i < 25; i++) {
      const d = document.createElement("i");
      const w = vec[i] > 0.5, r = vec[25 + i] > 0.5;
      d.className = (w ? "w" : "f") + (r ? " r" : "") + (ref && (ref[i] !== vec[i] || ref[25 + i] !== vec[25 + i]) ? " fix" : "");
      el.appendChild(d);
    }
  }
  function bars(el, vals, kind) {
    el.innerHTML = ""; const mx = Math.max(1e-6, ...vals.map(Math.abs));
    vals.forEach((v, i) => { const d = document.createElement("i"); const f = Math.abs(v) / mx;
      if (kind === "heat") d.style.background = v >= 0 ? `rgba(43,111,143,${0.12 + 0.88 * f})` : `rgba(181,101,43,${0.12 + 0.88 * f})`;
      else { d.style.height = `${8 + 92 * Math.max(0, (v - Math.min(...vals)) / (Math.max(...vals) - Math.min(...vals) + 1e-9))}%`; d.textContent = "↑↓←→"[i]; }
      d.title = `${kind === "heat" ? "h" + i : "↑↓←→"[i]} = ${v.toFixed(4)}`; el.appendChild(d); });
  }
  function panel(prefix, run, fr) {
    const box = $(prefix);
    if (!run) { box.hidden = true; return; } box.hidden = false;
    drawWorld(box.querySelector("canvas"), run, fr);
    box.querySelector(".title").textContent = run.m.label;
    const st = fr.done ? (fr.success ? "all 5 collected" : "out of steps") : "running";
    box.querySelector(".status").textContent = `step ${fr.t} · collected ${fr.collected}/${run.grid.nRes} · ${st}`;
    const L = fr.last;
    if (L) {
      drawView(box.querySelector(".raw"), L.raw); drawView(box.querySelector(".filt"), L.x, L.raw);
      bars(box.querySelector(".logits"), L.logits, "logit"); bars(box.querySelector(".hidden"), L.h, "heat");
      box.querySelector(".gate").textContent = run.filt ? (L.gate ? `gate on: memory replaces the view (${fr.corrections} bits corrected so far)` : "gate off: clean bypass") : "no filter";
      box.querySelector(".gate").classList.toggle("on", !!L.gate);
    }
  }
  function render() {
    const fr = state.frames[+$("#scrub").value] || snapshot();
    panel("#panelA", state.a, fr.a); panel("#panelB", state.b, fr.b);
    ruler(); arch();
  }

  // ---------------------------------------------------------------- signature: byte ruler
  function ruler() {
    const m = state.a.m, f = state.a.filt, H = m.H;
    const parts = [["model file", m.bytes, "copper"], ["recurrent state", 4 * H, "blue"], ["filter state", f ? f.stateBytes : 0, "gold"]];
    const total = parts.reduce((s, p) => s + p[1], 0), scale = Math.max(9000, total * 1.05);
    const el = $("#ruler"); el.innerHTML = "";
    let x = 0;
    for (const [name, v, c] of parts) { if (!v) continue;
      const d = document.createElement("div"); d.className = "seg " + c; d.style.left = `${100 * x / scale}%`; d.style.width = `${100 * v / scale}%`;
      d.title = `${name}: ${v.toLocaleString()} B`; el.appendChild(d); x += v; }
    // one label above the ruler, one below, so they never collide whatever the width or scale
    [[5000, "5,000 B model budget", ""], [8192, "8,192 B complete-agent budget", " below"]].forEach(([lim, lab, row]) => {
      if (lim > scale) return; const t = document.createElement("div");
      t.className = "lim" + row + (lim / scale > 0.5 ? " r" : ""); t.style.left = `${100 * lim / scale}%`; t.dataset.l = lab; el.appendChild(t); });
    $("#rulerText").innerHTML = parts.filter((p) => p[1]).map(([n, v, c]) => `<span class="k ${c}"></span>${n} <b>${v.toLocaleString()} B</b>`).join("") +
      `<span class="sum">declared agent data ${total.toLocaleString()} B · ${m.params.toLocaleString()} parameters · ${m.format} · SHA-256 ${m.sha256.slice(0, 12)}…</span>`;
    $("#rulerNote").textContent = scale > 9000 ? "Scale stretched to fit this agent." : "Excludes code, descriptors, stack and I/O (see the memory audit).";
  }

  // ---------------------------------------------------------------- architecture diagram
  function arch() {
    const f = $("#filter").value !== "none";
    document.querySelectorAll("#arch [data-on]").forEach((g) => {
      const k = g.dataset.on; g.classList.toggle("active", k === "core" || (k === "filter" && f));
    });
  }

  // ---------------------------------------------------------------- batch benchmark
  async function bench() {
    const n = Math.min(+$("#benchN").value, D.layouts.length), p = +$("#noise").value / 100, fname = $("#filter").value;
    const idxs = [+$("#modelA").value].concat(+$("#modelB").value >= 0 ? [+$("#modelB").value] : []);
    $("#benchOut").textContent = "Running…"; await new Promise((r) => setTimeout(r, 20));
    const rows = [];
    for (const mi of idxs) {
      let wins = 0, coll = 0;
      for (let i = 0; i < n; i++) {
        const lay = D.layouts[i], g = new C.Grid(lay), pol = new C.GRU(models[mi]), f = C.FILTERS[fname](), rng = C.mulberry32(lay.seed * 2654435761 >>> 0);
        while (!g.done) { let x = g.obs(p, rng); if (f) x = f.apply(x).x; g.step(pol.step(x)); }
        wins += g.success; coll += g.collected;
      }
      rows.push({ model: models[mi].label, sha256: models[mi].sha256, filter: fname, noise: p, layouts: n, wins, success: wins / n, collected: coll });
    }
    state.history.push(...rows);
    $("#benchOut").innerHTML = rows.map((r) => `<div><b>${r.model}</b> + ${r.filter} at ${(100 * r.noise).toFixed(1)}% noise: <b>${r.wins}/${r.layouts}</b> episodes collected all resources</div>`).join("");
    $("#history").innerHTML = state.history.map((r) => `<tr><td>${r.model}</td><td>${r.filter}</td><td>${(100 * r.noise).toFixed(1)}%</td><td>${r.wins}/${r.layouts}</td></tr>`).join("");
  }
  function exportResults() {
    const blob = new Blob([JSON.stringify({ generated: new Date().toISOString(), note: "Browser runs: noise drawn from a JS PRNG, not the Python stream; layouts from the dev split.", results: state.history }, null, 1)], { type: "application/json" });
    const a = document.createElement("a"); a.href = URL.createObjectURL(blob); a.download = "ascent-browser-results.json"; a.click();
  }

  // ---------------------------------------------------------------- pareto
  function pareto() {
    const pts = D.pareto || [], el = $("#pareto");
    if (!pts.length) { el.innerHTML = "<p>No evaluated checkpoints embedded.</p>"; return; }
    const W = 640, H = 300, pad = 44, xs = pts.map((p) => Math.log10(p.bytes)), x0 = Math.floor(Math.min(...xs) * 2) / 2, x1 = Math.ceil(Math.max(...xs) * 2) / 2;
    const X = (b) => pad + (W - 2 * pad) * (Math.log10(b) - x0) / (x1 - x0), Y = (s) => H - pad - (H - 2 * pad) * s;
    let svg = `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="Success rate against model bytes">`;
    for (let s = 0; s <= 1.001; s += 0.25) svg += `<line x1="${pad}" x2="${W - pad}" y1="${Y(s)}" y2="${Y(s)}" class="gl"/><text x="${pad - 6}" y="${Y(s) + 4}" class="ax" text-anchor="end">${Math.round(100 * s)}%</text>`;
    for (let e = Math.ceil(x0); e <= x1; e++) svg += `<text x="${X(10 ** e)}" y="${H - pad + 18}" class="ax" text-anchor="middle">${(10 ** e).toLocaleString()} B</text>`;
    for (const lim of [512, 1000, 2500, 5000]) if (Math.log10(lim) > x0 && Math.log10(lim) < x1) svg += `<line x1="${X(lim)}" x2="${X(lim)}" y1="${pad - 10}" y2="${H - pad}" class="lim"/>`;
    for (const p of pts) svg += `<g class="pt ${p.kind}"><circle cx="${X(p.bytes)}" cy="${Y(p.success)}" r="5"><title>${p.label}: ${p.bytes.toLocaleString()} B, ${(100 * p.success).toFixed(1)}% (${p.split})</title></circle><text x="${X(p.bytes) + 8}" y="${Y(p.success) - 6}">${p.label}</text></g>`;
    el.innerHTML = svg + "</svg>" + `<p class="cap">${D.paretoCaption || ""}</p>`;
  }

  // ---------------------------------------------------------------- import
  $("#import").addEventListener("change", async (ev) => {
    const f = ev.target.files[0]; if (!f) return;
    try { const m = C.parsePico(new Uint8Array(await f.arrayBuffer())); m.label = f.name.replace(/\.pico$/, ""); models.push(m);
      refreshSelects(); $("#modelA").value = String(models.length - 1); $("#importMsg").textContent = `Loaded ${f.name}: ${m.format}, hidden ${m.H}, checksum verified.`; reset(); }
    catch (e) { $("#importMsg").textContent = `Could not load ${f.name}: ${e.message}. Only verified PICO v1/v2 GRU files are accepted.`; }
  });

  ["#modelA", "#modelB", "#filter", "#layout"].forEach((s) => $(s).addEventListener("change", reset));
  $("#noise").addEventListener("input", () => { $("#noiseVal").textContent = `${(+$("#noise").value).toFixed(1)}%`; });
  $("#step").addEventListener("click", step); $("#play").addEventListener("click", play); $("#reset").addEventListener("click", reset);
  $("#scrub").addEventListener("input", () => { stop(); render(); });
  $("#benchRun").addEventListener("click", bench); $("#export").addEventListener("click", exportResults);
  document.querySelectorAll("nav.tabs button").forEach((b) => b.addEventListener("click", () => {
    document.querySelectorAll("nav.tabs button").forEach((x) => x.setAttribute("aria-selected", x === b));
    document.querySelectorAll(".tab").forEach((t) => (t.hidden = t.id !== b.dataset.tab));
  }));
  $("#noiseVal").textContent = `${(+$("#noise").value).toFixed(1)}%`;
  $("#build").textContent = D.build;
  reset(); pareto();
})();
