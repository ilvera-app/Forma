// sq1/contracts2.mjs [trials] [libFilter]: kind (b), 3-call round trips that START from a value the library made itself.
// y1 = g(x) (x from g's recorded inputs) ; y2 = f(y1 ...) ; y3 = g(<from y2>) ; contract "y3 = y1".
// Learned when it holds in >= 60% of trials where all three calls return (and >= 8 holds). Breaks are candidates, judged by hand.
import os from 'node:os'; try { os.setPriority(19); } catch { }
import { PIN, reseed, protoCheckAndRestore } from '../cp1/lib/pins.mjs';
import { makeRealLoader, callReal } from '../lw1/ts/harness.mjs';
import { enc, dec } from '../cp1/lib/codec.mjs';
import { libMeta, pools, rng, AI } from './lib.mjs';
import { writeFileSync, readdirSync } from 'node:fs';
const T = +(process.argv[2] || 80); const only = process.argv[3] && process.argv[3] !== 'all' ? process.argv[3] : null;
const W = (v) => { try { return JSON.stringify(enc(v)); } catch { return '?'; } };
const cp = (v) => dec(enc(v));
const near = (a, b) => {
  if (Object.is(a, b)) return true;
  if (typeof a === 'number' && typeof b === 'number') return Math.abs(a - b) <= 1e-9 * Math.max(1, Math.abs(a), Math.abs(b));
  if (a instanceof Date && b instanceof Date) return near(a.getTime(), b.getTime());
  if (a && b && typeof a === 'object' && typeof b === 'object') {
    if (Array.isArray(a) !== Array.isArray(b)) return false;
    if (ArrayBuffer.isView(a) || ArrayBuffer.isView(b)) return W(a) === W(b);
    const ka = Object.keys(a), kb = Object.keys(b); if (ka.length !== kb.length) return false;
    return ka.every(k => kb.includes(k) && near(a[k], b[k]));
  }
  return false;
};
const prim = (v) => v === null || (typeof v !== 'object' && typeof v !== 'function');
const res = {};
for (const lib of readdirSync(AI + '/sq1/snap/out').filter(l => !only || l === only)) {
  const t0 = performance.now(); const meta = libMeta(lib); const fm = new Map(meta.fns.map(f => [f.key, f]));
  const keys = meta.fns.filter(f => f.pub).map(f => f.key); const P = pools(meta, keys, true); const ks = keys.filter(k => P[k].good.length);
  const sh = (k) => (k.split('::')[1] === 'module.exports' || ks.filter(q => q.split('::')[1] === k.split('::')[1]).length > 1) ? k.replace(/\.js::/, ':').replace(/^.*\//, '') : k.split('::')[1];
  const R = rng(0xbead + lib.length * 131 + lib.charCodeAt(2));
  const flows = {};
  for (const g of ks) for (const f of ks) {
    if (f === g) continue;
    for (let t = 0; t < T; t++) {
      PIN.now = 1700000000000; PIN.seed = 123456789; reseed();
      const L = makeRealLoader(); const G = L.get(fm.get(g).file, fm.get(g).name), F = L.get(fm.get(f).file, fm.get(f).name);
      const x = R.pick(P[g].good).in.map(dec); const xs = W(x);
      const r1 = callReal(G, cp(x)); protoCheckAndRestore(); if (r1.hang || 'e' in r1) continue; const y1 = r1.v;
      const xf = R.pick(P[f].good).in.map(dec);
      const fargs = [['f(y1)', [y1]], ['f(y1, other f-args)', [y1, ...xf.slice(1)]]];
      if (y1 && typeof y1 === 'object' && !Array.isArray(y1) && !ArrayBuffer.isView(y1)) { const pv = Object.values(y1); let n = 0; while (n < pv.length && prim(pv[n])) n++; if (n) fargs.push(['f(prim parts of y1, other f-args)', [...pv.slice(0, n), ...xf.slice(n)]]); }
      for (const [fv, fa] of fargs) {
        const r2 = callReal(F, fa.map(cp)); protoCheckAndRestore(); if (r2.hang || 'e' in r2) continue; const y2 = r2.v;
        const gargs = [['g(y2)', [y2]], ['g(y2, x rest)', [y2, ...x.slice(1)]]];
        if (y2 && typeof y2 === 'object' && !Array.isArray(y2) && !ArrayBuffer.isView(y2)) { const pv = Object.values(y2); let n = 0; while (n < pv.length && prim(pv[n])) n++; if (n) gargs.push(['g(prim parts of y2, x rest)', [...pv.slice(0, n), ...x.slice(n)]]); }
        for (const [gv, ga] of gargs) {
          const id = `${sh(g)} -> ${sh(f)} -> ${sh(g)} | ${fv} ; ${gv} = y1`;
          const F_ = flows[id] = flows[id] || { trials: 0, both: 0, holds: 0, viol: [], gthrow: [], seen: new Set() };
          F_.trials++;
          const r3 = callReal(G, ga.map(cp)); protoCheckAndRestore(); if (r3.hang) continue;
          if ('e' in r3) { if (!F_.seen.has(xs) && F_.gthrow.length < 10) { F_.seen.add(xs); F_.gthrow.push({ x: xs.slice(0, 300), y1: W(y1).slice(0, 300), y2: W(y2).slice(0, 300), err: String(r3.e && r3.e.message || r3.e).slice(0, 160) }); } continue; }
          F_.both++;
          if (near(r3.v, y1)) F_.holds++;
          else if (!F_.seen.has(xs) && F_.viol.length < 10) { F_.seen.add(xs); F_.viol.push({ x: xs.slice(0, 300), y1: W(y1).slice(0, 300), y2: W(y2).slice(0, 300), y3: W(r3.v).slice(0, 300) }); }
        }
      }
    }
  }
  const learned = Object.entries(flows).filter(([id, v]) => v.both >= 8 && v.holds / v.both >= 0.6 && v.holds >= 8).map(([id, v]) => ({ id, trials: v.trials, both: v.both, holds: v.holds, rate: +(v.holds / v.both).toFixed(3), nviol: v.both - v.holds, ngthrow: v.trials - v.both, viol: v.viol, gthrow: v.gthrow }));
  res[lib] = { fns: ks.map(sh), flows: Object.keys(flows).length, learned, sec: Math.round((performance.now() - t0) / 1000) };
  console.log(lib, 'flows', Object.keys(flows).length, 'learned', learned.length, (learned.map(l => `${l.id} ${l.holds}/${l.both} viol=${l.nviol} gthrow=${l.ngthrow}`).join(' ;; ')).slice(0, 2500), res[lib].sec + 's');
  writeFileSync(AI + '/sq1/out/contracts2' + (only ? '_' + only : '') + '.json', JSON.stringify(res, null, 1));
}
