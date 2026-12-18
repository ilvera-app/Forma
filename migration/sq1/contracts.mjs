// sq1/contracts.mjs [trials] [libFilter]: kind (b). JS original only.
// Two-call flows over public functions: z = g(<made from f's call>). A flow is a LEARNED contract when z equals a target
// (f's first input = inverse/round trip, f's output = idempotence, another input of f = state set->get) in >= 60% of the trials where both calls return.
// Every trial that breaks a learned contract is a candidate (judged by hand). Writes out/contracts.json
import os from 'node:os'; try { os.setPriority(19); } catch { }
import { PIN, reseed, protoCheckAndRestore } from '../cp1/lib/pins.mjs';
import { makeRealLoader, callReal } from '../lw1/ts/harness.mjs';
import { enc, dec } from '../cp1/lib/codec.mjs';
import { libMeta, pools, rng, AI } from './lib.mjs';
import { writeFileSync, readdirSync } from 'node:fs';
const T = +(process.argv[2] || 80); const only = process.argv[3] && process.argv[3] !== 'all' ? process.argv[3] : null;
const W = (v) => { try { return JSON.stringify(enc(v)); } catch { return '?'; } };
const near = (a, b) => {   // same, or numbers equal to 1e-9 relative (float round trips)
  if (Object.is(a, b)) return true;
  if (typeof a === 'number' && typeof b === 'number') return Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b));
  if (a instanceof Date && b instanceof Date) return near(a.getTime(), b.getTime());
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    if (Array.isArray(a) !== Array.isArray(b)) return false;
    if (ArrayBuffer.isView(a) && ArrayBuffer.isView(b)) return W(a) === W(b);
    const ka = Object.keys(a), kb = Object.keys(b); if (ka.length !== kb.length) return false;
    return ka.every(k => kb.includes(k) && near(a[k], b[k]));
  }
  return false;
};
const res = {};
for (const lib of readdirSync(AI + '/sq1/snap/out').filter(l => !only || l === only)) {
  const t0 = performance.now(); const meta = libMeta(lib); const fm = new Map(meta.fns.map(f => [f.key, f]));
  const keys = meta.fns.filter(f => f.pub).map(f => f.key); const P = pools(meta, keys, true); const ks = keys.filter(k => P[k].good.length);
  const R = rng(0xc0ffee + lib.length * 31 + lib.charCodeAt(1));
  const flows = {};   // id -> {trials, both, holds, viol:[], gthrow:[]}
  for (const f of ks) for (const g of ks) {
    for (let t = 0; t < T; t++) {
      PIN.now = 1700000000000; PIN.seed = 123456789; reseed();
      const L = makeRealLoader(); const F = L.get(fm.get(f).file, fm.get(f).name), G = L.get(fm.get(g).file, fm.get(g).name);
      const x = R.pick(P[f].good).in.map(dec); const x0 = x.map(v => dec(enc(v)));   // x0 = copy of the inputs before the call
      const r = callReal(F, x); protoCheckAndRestore(); if (r.hang || 'e' in r) continue;
      const y = r.v; const gn = Math.max(1, P[g].nargs);
      const restG = R.pick(P[g].good).in.slice(1).map(dec);
      const variants = [['g(y)', [y]], ['g(y, f-options)', [y, ...x.slice(1)]], ['g(y, other g-args)', [y, ...restG]]];
      if (y && typeof y === 'object' && !ArrayBuffer.isView(y)) variants.push(['g(...parts of y)', Object.values(y).slice(0, gn)]);
      if (x.length > gn) variants.push(['g(f-inputs after f, first ' + gn + ')', x.slice(0, gn)]);
      for (const [vn, args0] of variants) {
        // fresh copies so variants do not disturb each other (y and x are re-made from their encodings; the state variant keeps the changed x)
        const args = args0.map(v => dec(enc(v)));
        const z = callReal(G, args); protoCheckAndRestore(); if (z.hang) continue;
        const targets = [['= f input 1 (round trip)', x0[0]], ['= f output (idempotent)', y]];
        if (vn.startsWith('g(f-inputs')) for (let i = gn; i < x0.length; i++) targets.push(['= f input ' + (i + 1) + ' (state)', x0[i]]);
        for (const [tn, tv] of targets) {
          if (tn.includes('idempotent') && f !== g) continue;
          const sh = (k) => (k.split('::')[1] === 'module.exports' || ks.filter(q => q.split('::')[1] === k.split('::')[1]).length > 1) ? k.replace(/\.js::/, ':').replace(/^.*\//, '') : k.split('::')[1];
          const id = sh(f) + ' -> ' + sh(g) + ' | ' + vn + ' ' + tn;
          const F_ = flows[id] = flows[id] || { trials: 0, both: 0, holds: 0, viol: [], gthrow: [], seen: new Set() };
          F_.trials++;
          if ('e' in z) { const k = W(x0).slice(0, 300); if (!F_.seen.has(k) && F_.gthrow.length < 8) { F_.seen.add(k); F_.gthrow.push({ x: W(x0).slice(0, 300), y: W(y).slice(0, 300), err: String(z.e && z.e.message || z.e).slice(0, 160) }); } continue; }
          F_.both++;
          if (near(z.v, tv) || (z.v !== null && tv !== null && typeof z.v !== 'object' && typeof tv !== 'object' && z.v !== undefined && String(z.v) === String(tv))) F_.holds++;
          else { const k = W(x0).slice(0, 300); if (!F_.seen.has(k) && F_.viol.length < 8) { F_.seen.add(k); F_.viol.push({ x: W(x0).slice(0, 300), y: W(y).slice(0, 300), z: W(z.v).slice(0, 300), want: W(tv).slice(0, 300) }); } }
        }
      }
    }
  }
  const learned = Object.entries(flows).filter(([id, v]) => v.both >= 8 && v.holds / v.both >= 0.6 && v.holds >= 8).map(([id, v]) => ({ id, trials: v.trials, both: v.both, holds: v.holds, rate: +(v.holds / v.both).toFixed(3), nviol: v.both - v.holds, ngthrow: v.trials - v.both, viol: v.viol, gthrow: v.gthrow }));
  res[lib] = { fns: ks.map(k => k.split('::')[1]), flows: Object.keys(flows).length, learned, sec: Math.round((performance.now() - t0) / 1000) };
  console.log(lib, 'flows', Object.keys(flows).length, 'learned', learned.length, learned.filter(l => l.nviol || l.ngthrow).map(l => `${l.id} ${l.holds}/${l.both} viol=${l.nviol} gthrow=${l.ngthrow}`).join(' ;; ').slice(0, 1500), res[lib].sec + 's');
  writeFileSync(AI + '/sq1/out/contracts' + (only ? '_' + only : '') + '.json', JSON.stringify(res, null, 1));
}
