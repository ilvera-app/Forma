// Re-run candidate / proven pairs in node. Input: jobs json. job = {id, i, fnB, witnesses:[[enc args]], nrand}
// A = original library function (real node) and lifted A (LW1 evaluator); B = rebuilt/simplified/planted term run by the LW1 evaluator.
import { readFileSync, writeFileSync } from 'node:fs';
import { TERMS, makeLw, genInputs, enc, dec, clone, same, callReal, callLw, resetRandom } from './jsutil.mjs';
import { makeRealLoader } from '../../lw1/ts/harness.mjs';
const jobs = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const real = makeRealLoader(); const lwA = makeLw(null);
const cn = (e) => e && e.constructor ? e.constructor.name : typeof e;
function eqRes(a, b) { // a,b = {v}|{e}
  if (('e' in a) !== ('e' in b)) return false;
  if ('e' in a) { if (cn(a.e) !== cn(b.e)) return false; if (cn(a.e) === 'Error' && a.e.message !== b.e.message) return false; return true; }
  return same(a.v, b.v);
}
const show = (r) => 'e' in r ? 'THROW ' + cn(r.e) + ': ' + (r.e && r.e.message) : (() => { try { return JSON.stringify(enc(r.v)); } catch { return String(r.v); } })();
const out = [];
for (const job of jobs) {
  const f = TERMS.funcs[job.i]; const rec = { id: job.id, witness: [], rand: null };
  try {
    const realF = real.get(f.abs, f.name); const aF = lwA.get(f.abs, f.name);
    const lwB = makeLw(job.fnB ? { absFile: f.abs, name: f.name, fn: job.fnB } : null);
    const bF = lwB.get(f.abs, f.name);
    const runR = (args) => { resetRandom(); return callReal(realF, clone(args)); };
    const runA = (args) => { resetRandom(); return callLw(aF, clone(args)); };
    const runB = (args) => { resetRandom(); return callLw(bF, clone(args)); };
    for (const w of (job.witnesses || [])) {
      const args = w.map(dec);
      const a = runA(args), b = runB(args);
      if (a.hang || b.hang) { rec.witness.push({ same: null, note: 'hang' }); continue; }
      const r = runR(args);
      rec.witness.push({ same: eqRes(a, b), a: show(a), b: show(b), realA: r.hang ? 'hang' : show(r), args: w });
    }
    if (job.nrand) {
      const ins = genInputs(job.i, job.nrand, 4242 + job.i * 7 + (job.seed || 0), !!job.primOnly);
      let n = 0, diff = 0, ex = null, vals = 0;
      for (const args of ins) {
        const r = runR(args); if (r.hang || r.heavy) continue;
        const b = runB(args); if (b.hang) continue;
        n++; if (!('e' in r)) vals++;
        if (!eqRes(r, b)) { diff++; if (!ex) ex = { args: args.map(enc), real: show(r), b: show(b) }; }
      }
      rec.rand = { n, vals, diff, ex };
    }
  } catch (e) { rec.error = String(e && e.stack || e).slice(0, 300); }
  out.push(rec);
}
writeFileSync(process.argv[3], JSON.stringify(out));
