// Run construct cases: node (real) vs lifted + LW1. usage: node run_cases.mjs [n=600]
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import { compareFn, ts, AI } from './harness.mjs';
import { liftSource } from './lift.mjs';
import * as L from './lw1.mjs';
import { CASES } from './cases.mjs';
const N = Number(process.argv[2] || 600); const only = process.argv[3];
const out = []; const fam = {};
for (const c of CASES) {
  if (only && !c.id.includes(only) && c.family !== only) continue;
  const rec = { family: c.family, id: c.id };
  try {
    const text = c.src;
    const sf = ts.createSourceFile('c.js', text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
    const node = sf.statements[0];
    const real = new Function('return (' + text + ')')();
    const { prog, unsupported } = liftSource(text, 'c.js');
    rec.unsupported = unsupported.map(u => u.kind + ':' + u.why);
    const host = { require() { throw new Error('no require'); }, importModule() { throw new Error('no import'); } };
    L.ctx.trace = true; L.ctx.used.clear();
    const mod = L.runModule('c.js', prog, host, L.newRegistry());
    const lw = L.getTop(mod, 'f');
    const pool = c.pool ? { strs: [...c.pool.strs || []], nums: [...c.pool.nums || []] } : null;
    rec.cmp = compareFn(real, lw, node, sf, text, pool, { n: N, seed: 777 });
    rec.used = [...L.ctx.used].sort();
    rec.status = rec.unsupported.length ? 'UNSUPPORTED' : rec.cmp.mismatches.length ? 'MISMATCH' : rec.cmp.n === 0 ? 'no-samples' : 'pass';
  } catch (e) { rec.status = 'load-error'; rec.error = String(e && e.stack || e).slice(0, 500); }
  out.push(rec);
  fam[c.family] = fam[c.family] || { pass: 0, bad: 0, n: 0, val: 0, thr: 0 };
  if (rec.status === 'pass') fam[c.family].pass++; else fam[c.family].bad++;
  if (rec.cmp) { fam[c.family].n += rec.cmp.n; fam[c.family].val += rec.cmp.bothValue; fam[c.family].thr += rec.cmp.bothThrow; }
  if (rec.status !== 'pass') console.log(rec.family + '/' + rec.id + ': ' + rec.status + (rec.cmp ? ' n=' + rec.cmp.n + ' val=' + rec.cmp.bothValue + ' ' + JSON.stringify(rec.cmp.mismatches[0] || '').slice(0, 500) : '') + (rec.error ? ' ' + rec.error : '') + (rec.unsupported && rec.unsupported.length ? ' ' + rec.unsupported : ''));
}
console.log(JSON.stringify(fam));
const tot = out.length, pass = out.filter(r => r.status === 'pass').length;
console.log('cases', tot, 'pass', pass);
if (!only) writeFileSync(path.join(AI, 'lw1/out/cases.json'), JSON.stringify(out, null, 1));
