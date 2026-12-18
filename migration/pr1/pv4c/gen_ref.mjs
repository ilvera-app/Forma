// Reference data: real node results of the ORIGINAL library functions on primitive-only inputs (to validate the symbolic model).
import { writeFileSync } from 'node:fs';
import { TERMS, genInputs, nodeInfo, enc, clone, callReal, resetRandom } from './jsutil.mjs';
import { makeRealLoader } from '../../lw1/ts/harness.mjs';
const N = Number(process.argv[2] || 80);
const real = makeRealLoader(); const out = [];
for (let i = 0; i < TERMS.funcs.length; i++) {
  const f = TERMS.funcs[i]; const rec = { i, lib: f.lib, name: f.name, cases: [] };
  try {
    const realF = real.get(f.abs, f.name);
    if (typeof realF !== 'function') { rec.err = 'no real fn'; out.push(rec); continue; }
    const ins = genInputs(i, N, 777 + i, true);
    for (const args of ins) {
      resetRandom();
      const r = callReal(realF, clone(args));
      if (r.hang || r.heavy) continue;
      const e = 'e' in r ? ['throw', r.e && r.e.constructor ? r.e.constructor.name : 'x', String(r.e && r.e.message)] : enc(r.v);
      rec.cases.push({ args: args.map(enc), res: e });
    }
  } catch (e) { rec.err = String(e).slice(0, 200); }
  out.push(rec);
}
writeFileSync('data/ref.json', JSON.stringify(out));
console.log(out.length, out.reduce((a, r) => a + r.cases.length, 0), out.filter(r => r.err).length);
