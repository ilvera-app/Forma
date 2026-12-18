import { Gen, CFG } from './gen.ts';
import { loadModel } from './model.ts';
import { runA, rng, randArgs, show } from '../toyworld/core1/core.ts';
import { envOf } from '../toyworld/core1_fix/hidden.ts';
import { readFileSync } from 'node:fs';
CFG.lib = JSON.parse(readFileSync('plug/lib120.json', 'utf8')).lib; CFG.cache = true;
const g: any = new Gen(loadModel('C:/Users/ilver/Desktop/AI/toyworld/scale1/out/model_W2D3.json'));
const items = JSON.parse(readFileSync('bench/' + (process.argv[2] ?? 'b2') + '.json', 'utf8'));
let tot = 0, withLib = 0, libTried = 0, libPass = 0;
for (const h of items.slice(0, 12)) {
  const pr = { params: h.params, ret: h.ret, body: h.body }; const R = rng(h.seed); const rows = []; for (let i = 0; i < 16; i++) rows.push(randArgs(pr, R));
  const w = { ctx: pr.params.map(([n, t]: any) => [n, t]), rt: pr.ret, envs: rows.map(a => envOf(pr, a)), entries: rows.map(a => ({ k: 'eq', v: runA(pr, a) })) };
  g.reset(1500, 20000); const cc = g.conc(w); if (!cc) continue;
  const lm = g.libMoves(w, cc); tot++; if (lm.length) withLib++;
  libTried += lm.length; for (const m of lm.slice(0, 20)) if (m.check()) libPass++;
  console.log(h.name, 'size', h.size, 'lib moves', lm.length, 'examples', lm.slice(0, 3).map((m: any) => m.idea + ' ' + show(m.e).slice(0, 60)).join(' ; '));
}
console.log('wishes', tot, 'with lib moves', withLib, 'moves', libTried, 'passing check (first 20 each)', libPass);
