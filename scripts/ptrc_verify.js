// node scripts/ptrc_verify.js <model.pico> <trace.ptrc> [tol]  -> JSON; exit 0 pass, 1 fail.
// Runs the browser lab's own inference code (web/src/core.js) on every recorded observation of a PTRC trace.
const fs = require("fs"), path = require("path");
const C = require(path.join(__dirname, "..", "web", "src", "core.js"));
const [model, trace, tolArg] = process.argv.slice(2);
const tol = tolArg ? Number(tolArg) : 1e-5;
const m = C.parsePico(new Uint8Array(fs.readFileSync(model)));
const b = fs.readFileSync(trace), dv = new DataView(b.buffer, b.byteOffset, b.byteLength);
if (b.toString("latin1", 0, 4) !== "PTRC") { console.error("bad trace"); process.exit(2); }
const nE = dv.getUint32(4, true), inD = dv.getUint32(8, true), outD = dv.getUint32(12, true);
if (outD !== 4) { console.error("JS lab GRU has 4 outputs"); process.exit(2); }
let off = 16, steps = 0, match = 0, maxe = 0;
const g = new C.GRU(m);
for (let e = 0; e < nE; e++) {
  const ns = dv.getUint32(off + 4, true); off += 12; g.reset();
  for (let s = 0; s < ns; s++) {
    const x = new Float32Array(inD);
    for (let i = 0; i < inD; i++) x[i] = dv.getFloat32(off + 4 * i, true);
    const a = g.step(x);
    for (let j = 0; j < outD; j++) maxe = Math.max(maxe, Math.abs(g.logits[j] - dv.getFloat32(off + 4 * (inD + j), true)));
    if (a === dv.getUint32(off + 4 * (inD + outD), true)) match++;
    steps++; off += 4 * (inD + outD) + 4;
  }
}
const pass = match === steps && maxe < tol;
console.log(JSON.stringify({ exec: "web/src/core.js", steps, action_matches: match, max_abs_logit_err: maxe, tol, pass }));
process.exit(pass ? 0 : 1);
