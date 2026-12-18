// real node results of an original function on given encoded args. input: [{i, cases:[[enc args]]}] -> output [{i, res:[enc|['throw',cls]]}]
import { readFileSync, writeFileSync } from 'node:fs';
import { TERMS, enc, dec, callReal, resetRandom, clone } from './jsutil.mjs';
import { makeRealLoader } from '../../lw1/ts/harness.mjs';
const jobs = JSON.parse(readFileSync(process.argv[2], 'utf8')); const real = makeRealLoader(); const out = [];
for (const j of jobs) {
  const f = TERMS.funcs[j.i]; const realF = real.get(f.abs, f.name); const res = [];
  for (const c of j.cases) { resetRandom(); const r = callReal(realF, c.map(dec)); res.push(r.hang ? ['hang'] : 'e' in r ? ['throw', r.e && r.e.constructor ? r.e.constructor.name : 'x'] : enc(r.v)); }
  out.push({ i: j.i, res });
}
writeFileSync(process.argv[3], JSON.stringify(out));
