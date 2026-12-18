// Run the 181 benchmark functions: lift -> LW1 evaluator vs real node. Writes ../out/funcs.json
// usage: node run_funcs.mjs [n=400] [libFilter]
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { makeRealLoader, makeLwLoader, compareFn, findFns, ts, AI } from './harness.mjs';
import * as L from './lw1.mjs';
import { AIM } from './aim.mjs';
const N = Number(process.argv[2] || 400); const filt = process.argv[3];
const table = JSON.parse(readFileSync(path.join(AI, 'rb1/out/table_final.json'), 'utf8'));
const out = [];
for (const row of table) {
  if (filt && row.lib !== filt) continue;
  const file = path.join(AI, 'rb1/repos', row.lib, 'package', row.file).replace(/\\/g, '/');
  const rec = { lib: row.lib, file: row.file, name: row.name };
  try {
    const real = makeRealLoader(), lw = makeLwLoader();
    const text = readFileSync(file, 'utf8');
    const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
    const fns = findFns(sf);
    let cands = fns.filter(f => f.name === row.name || (row.name === 'module.exports' && /^(module\.exports|default)$/.test(f.name)));
    // prefer the same parameter count as the census choice (first with matching arity)
    const node = (cands.find(c => c.node.parameters.length === (row.types || []).length) || cands[0]).node;
    const realF = real.get(file, row.name);
    const lwF = lw.get(file, row.name);
    const un = lw.unsup.get(file) || [];
    const s0 = node.getStart(sf), e0 = node.end;
    rec.unsupportedInFn = un.filter(u => u.pos >= s0 && u.end <= e0).map(u => u.kind + ':' + u.why);
    rec.unsupportedModule = un.filter(u => !(u.pos >= s0 && u.end <= e0)).map(u => u.kind + ':' + u.why + ':' + u.text.slice(0, 40));
    if (typeof realF !== 'function') { rec.status = 'no-real-fn'; out.push(rec); continue; }
    if (typeof lwF !== 'function') { rec.status = 'no-lw-fn'; out.push(rec); continue; }
    L.ctx.cap = Number(process.env.LW1_CAP || 8000000);
    const key = row.lib + '/' + row.name;
    rec.cmp = compareFn(realF, lwF, node, sf, text, null, { n: N, aim: AIM[key] });
    rec.status = rec.cmp.mismatches.length ? 'MISMATCH' : rec.cmp.n === 0 ? 'no-samples' : 'pass';
  } catch (e) { rec.status = 'load-error'; rec.error = String(e && e.stack || e).slice(0, 400); }
  out.push(rec);
  process.stdout.write(`${rec.lib}/${rec.name}: ${rec.status}${rec.cmp ? ' n=' + rec.cmp.n + ' val=' + rec.cmp.bothValue + ' dist=' + rec.cmp.distinct : ''}${rec.unsupportedInFn && rec.unsupportedInFn.length ? ' UNSUP ' + rec.unsupportedInFn.join(',') : ''}\n`);
}
if (!filt) writeFileSync(path.join(AI, 'lw1/out/funcs.json'), JSON.stringify(out, null, 1));
const c = {}; for (const r of out) c[r.status] = (c[r.status] || 0) + 1; console.log(c);
