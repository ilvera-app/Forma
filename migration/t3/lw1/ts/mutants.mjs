// Negative control: change one operator / constant in the lifted term of each construct case; the test must NOTICE (mismatch).
// A harness that cannot see a planted bug would make "0 mismatches" worthless.
import { writeFileSync } from 'node:fs';
import path from 'node:path';
import { compareFn, ts, AI } from './harness.mjs';
import { liftSource } from './lift.mjs';
import * as L from './lw1.mjs';
import { CASES } from './cases.mjs';
const SWAP = { add: 'sub', sub: 'add', mul: 'div', band: 'bor', bor: 'band', bxor: 'band', shl: 'shr', shr: 'ushr', ushr: 'shr', lt: 'le', le: 'lt', gt: 'ge', ge: 'gt', seq: 'sne', mod: 'mul', div: 'mul', pow: 'mul' };
function sites(t, path = [], out = []) { // positions of mutable nodes inside a term
  if (!Array.isArray(t)) return out;
  if (t[0] === 'bin' && SWAP[t[1]]) out.push({ kind: 'op', path: [...path] });
  if (t[0] === 'num' && typeof t[1] === 'number') out.push({ kind: 'num', path: [...path] });
  if (t[0] === 'and' || t[0] === 'or') out.push({ kind: 'logic', path: [...path] });
  if (t[0] === 'if' || t[0] === 'cond') out.push({ kind: 'cond', path: [...path] });
  if (t[0] === 'break' || t[0] === 'continue') out.push({ kind: 'ctl', path: [...path] });
  if (t[0] === 'mcall' && typeof t[2] === 'string') out.push({ kind: 'method', path: [...path] });
  t.forEach((c, i) => { if (Array.isArray(c)) sites(c, [...path, i], out); else if (c && typeof c === 'object') for (const k of Object.keys(c)) if (Array.isArray(c[k])) sites(c[k], [...path, i, k], out); });
  return out;
}
const at = (t, p) => p.reduce((a, k) => a[k], t);
function mutate(prog, site) {
  const p = JSON.parse(JSON.stringify(prog)); const node = at(p, site.path);
  if (site.kind === 'op') node[1] = SWAP[node[1]];
  else if (site.kind === 'num') node[1] = node[1] + 1;
  else if (site.kind === 'logic') node[0] = node[0] === 'and' ? 'or' : 'and';
  else if (site.kind === 'cond') { if (node[0] === 'if') { if (node[3]) { const a = node[2]; node[2] = node[3]; node[3] = a; } else node[1] = ['un', 'not', node[1]]; } else { const a = node[2]; node[2] = node[3]; node[3] = a; } }
  else if (site.kind === 'ctl') { node[0] = node[0] === 'break' ? 'continue' : 'break'; }
  else if (site.kind === 'method') { const M = { slice: 'substring', indexOf: 'lastIndexOf', toUpperCase: 'toLowerCase', toLowerCase: 'toUpperCase', trim: 'trimStart', push: 'unshift', pop: 'shift', floor: 'ceil', ceil: 'floor', join: 'concat', reverse: 'sort', max: 'min', min: 'max' }; if (M[node[2]]) node[2] = M[node[2]]; else return null; }
  return p;
}
let total = 0, caught = 0, equivalent = 0; const missed = [];
for (const c of CASES) {
  const text = c.src; const sf = ts.createSourceFile('c.js', text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS); const node = sf.statements[0];
  const real = new Function('return (' + text + ')')();
  const { prog } = liftSource(text, 'c.js');
  const ss = sites(prog);
  // up to 3 mutants per case, spread over the sites
  const pick = ss.length <= 3 ? ss : [ss[0], ss[Math.floor(ss.length / 2)], ss[ss.length - 1]];
  for (const s of pick) {
    const m = mutate(prog, s); if (!m) continue;
    const host = { require() { throw new Error('x'); }, importModule() { throw new Error('x'); } };
    let lw; try { lw = L.getTop(L.runModule('c.js', m, host, L.newRegistry()), 'f'); } catch { continue; }
    const pool = c.pool ? { strs: [...c.pool.strs || []], nums: [...c.pool.nums || []] } : null;
    const r = compareFn(real, lw, node, sf, text, pool, { n: 300, seed: 5 });
    total++; if (r.mismatches.length) caught++; else { missed.push(c.family + '/' + c.id + ':' + s.kind); }
  }
}
console.log(JSON.stringify({ mutants: total, caught, notCaught: total - caught, notCaughtList: missed }));
writeFileSync(path.join(AI, 'lw1/out/mutants.json'), JSON.stringify({ mutants: total, caught, missed }, null, 1));
