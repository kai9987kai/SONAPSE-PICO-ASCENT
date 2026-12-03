// node scripts/web_parity.js fixtures.json  -> JSON parity report (JS core vs Python traces)
const fs = require("fs");
const C = require("../web/src/core.js");
const fx = JSON.parse(fs.readFileSync(process.argv[2], "utf8"));
const out = [];
for (const m of fx.models) {
  const model = C.parsePico(fs.readFileSync(m.path));
  const rec = { model: m.name, sha256_js: model.sha256, sha256_py: m.sha256, params_js: model.params, steps: 0, action_eq: 0,
                gate_eq: 0, obs_eq: 0, max_logit_diff: 0, episodes: 0, trace_eq: 0, filter: m.filter };
  for (const ep of m.episodes) {
    const lay = fx.layouts[ep.layout];
    const g = new C.Grid(lay), pol = new C.GRU(model), f = m.filter === "none" ? null : C.FILTERS[m.filter]();
    let same = true;
    for (let t = 0; t < ep.obs.length; t++) {
      const raw = Float32Array.from(ep.obs[t]);
      let x = raw, gate = false;
      if (f) { const r = f.apply(raw); x = r.x; gate = r.gate; }
      const a = pol.step(x);
      rec.steps++; rec.action_eq += a === ep.actions[t]; rec.gate_eq += gate === ep.gates[t];
      rec.obs_eq += Array.from(x.slice(0, 50)).map((v) => (v > 0.5 ? 1 : 0)).join("") === ep.fbits[t];
      for (let k = 0; k < 4; k++) rec.max_logit_diff = Math.max(rec.max_logit_diff, Math.abs(pol.logits[k] - ep.logits[t][k]));
      if (a !== ep.actions[t]) same = false;
      // dynamics check: JS grid must stay in lockstep with Python's (clean case only)
      g.step(ep.actions[t]);
    }
    rec.episodes++; rec.trace_eq += same;
    rec.final_pos_match = (rec.final_pos_match ?? true) && g.pos[0] === ep.final_pos[0] && g.pos[1] === ep.final_pos[1] && g.collected === ep.collected;
  }
  out.push(rec);
}
console.log(JSON.stringify(out, null, 1));
