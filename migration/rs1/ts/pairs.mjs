// export original + restructured target functions (same pipeline as run_rs1.mjs) for the sx1 prover
import { writeFileSync } from 'node:fs';
import { table, fileOf, makeLoader, findTarget } from './common.mjs';
import { restructure } from './rules.mjs';
import { listPass, size, hooks } from './stmts.mjs';
import { loopPass } from './loops.mjs';
import { inlineAndPrune } from './modpass.mjs';
hooks.loop = loopPass;
const namesOf = new Map(); for (const r of table) { const f = fileOf(r); if (!namesOf.has(f)) namesOf.set(f, new Set()); namesOf.get(f).add(r.name); }
const SKIP = new Set(['directive', 'import', 'export', 'export-default', 'empty']);
function transform(prog, file) {
  let p = inlineAndPrune(prog, new Set([...(namesOf.get(file) || [])]));
  return p.map(s => { if (SKIP.has(s[0])) return s; let cur = s; for (let r = 0; r < 2; r++) { cur = listPass(cur, cur); if (size(cur) > 2500) continue; try { cur = restructure(cur).term; } catch (e) { } } return cur; });
}
const ld = makeLoader(transform); const out = [];
table.forEach((r, i) => { const f = fileOf(r); ld.load(f); const o = findTarget(ld.progs.get(f + ':orig'), r.name), n = findTarget(ld.progs.get(f), r.name); out.push({ i, lib: r.lib, name: r.name, abs: f, changed: JSON.stringify(o) !== JSON.stringify(n), fnNew: n }); });
writeFileSync('out/fnpairs.json', JSON.stringify(out));
console.log('pairs', out.length, 'changed', out.filter(x => x.changed).length);
