// RS1 pipeline: restructure the modules of the 181 benchmark functions, merge duplicates, re-check against node, measure.
// usage: node run_rs1.mjs [N=500] [libFilter]
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { table, fileOf, makeLoader, findTarget, metrics, makeRealLoader, compareFn, findFns, ts, AIM, L, AI } from './common.mjs';
import { restructure } from './rules.mjs';
import { listPass, size, stats as lstats, hooks } from './stmts.mjs';
import { loopPass, lloops } from './loops.mjs';
hooks.loop = loopPass;
import { inlineAndPrune, mergeDuplicates, mstats } from './modpass.mjs';
import { show } from './show.mjs';
const N = Number(process.argv[2] || 500); const filt = process.argv[3];
const rows = table.filter(r => !filt || r.lib === filt);
const namesOf = new Map(); for (const r of table) { const f = fileOf(r); if (!namesOf.has(f)) namesOf.set(f, new Set()); namesOf.get(f).add(r.name); }
const fired = {}; const failures = []; let egraphStmts = 0, egSkipped = 0, egErr = 0; let maxEn = 0;
const SKIP = new Set(['directive', 'import', 'export', 'export-default', 'empty']);
function transform(prog, file) {
  const protect = new Set([...(namesOf.get(file) || [])]);
  let p = inlineAndPrune(prog, protect);
  return p.map(s => {
    if (SKIP.has(s[0])) return s;
    let cur = s;
    for (let round = 0; round < 2; round++) {
      cur = listPass(cur, cur);
      if (size(cur) > 2500) { egSkipped++; continue; }
      try { const r = restructure(cur); egraphStmts++; maxEn = Math.max(maxEn, r.enodes); for (const k in r.fired) fired[k] = (fired[k] || 0) + r.fired[k]; cur = r.term; }
      catch (e) { egErr++; failures.push({ file, err: String(e && e.message).slice(0, 100) }); }
    }
    return cur;
  });
}
const t0 = Date.now();
// ---- phase A: restructure
const ldA = makeLoader(transform);
const loadErr = [];
for (const r of rows) { const f = fileOf(r); try { ldA.load(f); } catch (e) { loadErr.push(r.lib + '/' + r.name + ': ' + String(e && e.message).slice(0, 120)); } }
console.log('phase A done', ((Date.now() - t0) / 1000).toFixed(1) + 's', 'egraph runs', egraphStmts, 'skipped(big)', egSkipped, 'errors', egErr, 'max e-nodes', maxEn, 'load errors', loadErr.length);
const progsA = new Map(); for (const [k, v] of ldA.progs) if (!k.endsWith(':orig')) progsA.set(k, v);
// ---- phase B: merge duplicate helpers across the whole project
const { progs: progsB, shared, groups, saved } = mergeDuplicates(progsA, (f) => namesOf.get(f) || new Set());
console.log('merge groups', groups.length, 'nodes saved', saved);
// ---- phase C: verify against node
const real = makeRealLoader();
const ldB = makeLoader(null, progsB, shared);
const ldO = makeLoader(null);   // original
const out = []; const tot = { before: { nodes: 0, loops: 0, mutable: 0, hof: 0, ifs: 0, lets: 0 }, after: { nodes: 0, loops: 0, mutable: 0, hof: 0, ifs: 0, lets: 0 }, afterMerge: { nodes: 0 } };
let mism = 0, pass = 0, fnChanged = 0; const examples = [];
for (const r of rows) {
  const f = fileOf(r); const rec = { lib: r.lib, name: r.name };
  try {
    const origFn = findTarget(ldA.progs.get(f + ':orig'), r.name), newFn = findTarget(progsA.get(f), r.name);
    const mo = metrics(origFn), mn = metrics(newFn); rec.before = mo; rec.after = mn;
    for (const k in tot.before) { tot.before[k] += mo[k]; tot.after[k] += mn[k]; }
    if (JSON.stringify(origFn) !== JSON.stringify(newFn)) { fnChanged++; examples.push({ rec, d: mo.nodes - mn.nodes, origFn, newFn }); }
    const text = readFileSync(f, 'utf8'); const sf = ts.createSourceFile(f, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
    const fns = findFns(sf); const cands = fns.filter(x => x.name === r.name || (r.name === 'module.exports' && /^(module\.exports|default)$/.test(x.name)));
    const node = (cands.find(c => c.node.parameters.length === (r.types || []).length) || cands[0]).node;
    const realF = real.get(f, r.name); const newF = ldB.get(f, r.name);
    L.ctx.cap = Number(process.env.LW1_CAP || 8000000);
    const key = r.lib + '/' + r.name;
    const cmp = compareFn(realF, newF, node, sf, text, null, { n: N, aim: AIM[key] });
    rec.cmp = { n: cmp.n, ok: cmp.ok, bothValue: cmp.bothValue, bothThrow: cmp.bothThrow, distinct: cmp.distinct, mism: cmp.mismatches };
    rec.status = cmp.mismatches.length ? 'MISMATCH' : cmp.n === 0 ? 'no-samples' : 'pass';
  } catch (e) { rec.status = 'error'; rec.error = String(e && e.stack || e).slice(0, 300); }
  if (rec.status === 'pass') pass++; else mism++;
  out.push(rec);
  if (rec.status !== 'pass') console.log(r.lib + '/' + r.name, rec.status, JSON.stringify(rec.cmp?.mism || rec.error).slice(0, 300));
}
// module-level node totals
let modBefore = 0, modAfter = 0, modMerged = 0;
for (const [k, v] of ldA.progs) if (k.endsWith(':orig')) modBefore += size(v);
for (const [k, v] of progsA) modAfter += size(v);
for (const [k, v] of progsB) modMerged += size(v);
let sharedNodes = size(shared.S) + size(shared.L);
examples.sort((a, b) => b.d - a.d);
const summary = { rows: rows.length, pass, notPass: mism, fnChanged, tot, modBefore, modAfter, modMergedPlusShared: modMerged + sharedNodes, modMerged, sharedNodes, groups: groups.length, dupSaved: saved, fired, lstats, lloops, mstats, egraphStmts, egSkipped, egErr, maxEnodes: maxEn, loadErr, seconds: (Date.now() - t0) / 1000, N };
writeFileSync(path.join(AI, 'rs1/out/summary.json'), JSON.stringify(summary, null, 1));
writeFileSync(path.join(AI, 'rs1/out/rows.json'), JSON.stringify(out, null, 1));
writeFileSync(path.join(AI, 'rs1/out/groups.json'), JSON.stringify(groups, null, 1));
const ex = examples.slice(0, 40).map(e => `### ${e.rec.lib}/${e.rec.name}  nodes ${e.rec.before.nodes} -> ${e.rec.after.nodes}\n--- before\n${show(e.origFn)}\n--- after\n${show(e.newFn)}\n`).join('\n');
writeFileSync(path.join(AI, 'rs1/out/examples.txt'), ex);
console.log(JSON.stringify(summary, null, 1));
