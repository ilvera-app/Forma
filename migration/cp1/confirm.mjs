// cp1/confirm.mjs: confirm refutations IN NODE, each on a FRESH load (no history):
//  (1) the REAL function runs the refuting input again (pinned clock/random)  -> matches_recording (the recording is not order dependent / noise)
//  (2) for kind "lw1": the LW1 term is loaded fresh and run on the same input -> cand_isolated (the candidate is wrong in isolation, not only after earlier calls)
// usage: node confirm.mjs   reads out/confirm_in.json [{lib,fn,id,mid,kind,in}] -> out/confirm_out.json [{mid, real, matches_recording, cand_isolated, cand}]
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { PIN, reseed, protoCheckAndRestore } from './lib/pins.mjs';
import { makeRealLoader, makeLwLoader, callReal, AI } from '../lw1/ts/harness.mjs';
import * as L from '../lw1/ts/lw1.mjs';
import { clone } from '../lw1/ts/inputs.mjs';
import { enc, dec, outcomeDiff, firstDiff, isEngineErr } from './lib/codec.mjs';
import { loadRecording, diffCase } from './lib/replay.mjs';
const items = JSON.parse(readFileSync(AI + '/cp1/out/confirm_in.json', 'utf8')); const res = []; const recs = {};
const fileOf = (lib, f) => path.join(AI, 'rb1/repos', lib, 'package', f).split(String.fromCharCode(92)).join('/');
const toOut = (r) => { if (r.hang) return { out: { hang: 1 } }; if ('e' in r) { const e = r.e; const n = e && e.name ? String(e.name) : typeof e; const m = e && e.message !== undefined ? String(e.message) : String(e); return { out: { $throw: { name: n, msg: m, engine: isEngineErr(n, m) } } }; } return { out: { ok: enc(r.v) } }; };
for (const it of items) {
  const [file, name] = it.fn.split('::'); const R = recs[it.lib] || (recs[it.lib] = loadRecording(it.lib)); const c = (R.byFn.get(it.fn) || []).find(x => x.id === it.id);
  PIN.now = 1700000000000; PIN.seed = 123456789; reseed();
  const f = makeRealLoader().get(fileOf(it.lib, file), name); const a = clone(it.in.map(dec)); reseed(); const r = callReal(f, a); protoCheckAndRestore();
  const real = toOut(r); real.after = enc(a);
  const o = { mid: it.mid, real: real.out, matches_recording: c ? !diffCase(c, real) : null, cand_isolated: null };
  if (it.kind === 'lw1' && c) {
    try {
      PIN.now = 1700000000000; PIN.seed = 123456789; reseed();
      const lf = makeLwLoader().get(fileOf(it.lib, file), name); const a2 = it.in.map(dec); L.ctx.steps = 0; L.ctx.cap = 4000000; reseed();
      let g; try { const v = lf.apply(undefined, a2); protoCheckAndRestore(); g = { out: { ok: enc(v) }, after: enc(a2) }; } catch (e) { protoCheckAndRestore(); const n = e && e.name ? String(e.name) : typeof e; const m = e && e.message !== undefined ? String(e.message) : String(e); g = { out: { $throw: { name: n, msg: m, engine: isEngineErr(n, m) } }, after: enc(a2) }; }
      o.cand = g.out; o.cand_isolated = !!diffCase(c, g);
    } catch (e) { o.cand_error = String(e.message).slice(0, 100); }
  }
  res.push(o);
}
writeFileSync(AI + '/cp1/out/confirm_out.json', JSON.stringify(res, null, 1));
console.log(res.length, 'checked;', res.filter(x => x.matches_recording).length, 'real again equals recording;', res.filter(x => x.cand_isolated === true).length, 'lw1 wrong in isolation;', res.filter(x => x.cand_isolated === false).length, 'lw1 right in isolation (history effect)');
