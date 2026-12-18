// real1/check.ts: CHECK. Original (black box in node) against the rebuilt program printed to JavaScript (node), Python (real python) and the
// core evaluator, on fresh inputs (random + type edges + two independent judge sets + the original's own constants and neighbours: the
// judge may look at the code, the builder never did). Plus the equivalence prover: lifted original (core object) vs rebuilt (calls inlined).
import { writeFileSync, readFileSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { createRequire } from 'node:module';
import { rng, randArgs, ser, runA, show, size } from './tw/core1/core.ts';
import type { Prog, V, E, T } from './tw/core1/core.ts';
import { judgeEdges } from './tw/core1_fix/edges_judge.ts';
import { judge3Edges } from './tw/core1_fix2/judge3.ts';
import { tryProve } from './tw/equiv1/lib.ts';
import { findWitness, witnessOk, showVal } from './tw/equiv1/witness.ts';
import { loadRows, original, liftedToCore, inline, showE, bits, fmtOut, HERE } from './lib.ts';
import type { Fns } from './lib.ts';

const NRAND = Number(process.env.NRAND ?? 3000);
const built: any[] = JSON.parse(readFileSync((process.env.BUILT ?? HERE + '/out/built_0.json'), 'utf8'));
const printCant: { id: number }[] = JSON.parse(readFileSync(HERE + '/out/print_cant.json', 'utf8'));
const pc = new Set(printCant.map(p => p.id));
const rows = loadRows().filter(r => r.obj); const byId = new Map(rows.map(r => [r.id, r]));
const req = createRequire(import.meta.url);
const JSF = req(HERE + '/out/rebuilt.js');
const fns: Fns = new Map(); for (const b of built) if (b.status === 'built') fns.set(b.id, { params: byId.get(b.id)!.sig.map((_: any, i: number) => ['p' + i, 'num']), body: b.e });

const lits = (t: any, out: number[] = []): number[] => { if (t.k === 'num' && Number.isFinite(t.v)) out.push(t.v - 1, t.v, t.v + 1, -t.v, t.v + 0.5); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') lits(t[k], out); return out; };
const POOL = [0, -0, 1, -1, 2, -2, 0.5, -0.5, 3, 7, 12, 31, 100, 365, 400, 1000, 86400000, 1.7e12, -1.7e12, 2 ** 31, 2 ** 32, 2 ** 53, 2 ** 53 + 2, 1e15, 1e21, 1e300, -1e300, 1e-300, 5e-324, Infinity, -Infinity, NaN, 1 / 3, 0.1, 0.2, 4, 100.5, 2000, 1900, 2024];

const lines: string[] = []; const meta: { id: number; n: number }[] = [];
const expectAll: string[] = []; const detail: any = {};
for (const b of built) {
  if (b.status !== 'built' || pc.has(b.id)) continue;
  const r = byId.get(b.id)!; const f = original(r.src); const isB = b.ret === 'bool';
  const params: [string, T][] = r.sig.map((t: string, i: number) => ['p' + i, t === 'boolean' ? 'bool' : 'num']);
  const pr: Prog = { params, ret: (isB ? 'bool' : 'num') as T, body: ['lit', 0] };
  const R = rng(5000 + b.id);
  const L = lits(r.obj.body);
  const ins: V[][] = [];
  for (let i = 0; i < NRAND; i++) ins.push(params.map(([, t]) => { if (t === 'bool') return R.r() < 0.5; const u = R.r(); if (u < 0.25) return POOL[R.int(POOL.length)]; if (u < 0.45 && L.length) return L[R.int(L.length)]; if (u < 0.6) return R.int(2001) - 1000; if (u < 0.8) return (R.r() - 0.5) * 2 * 10 ** R.int(20); return Math.floor((R.r() - 0.5) * 4e12); }));
  const nrand = ins.length;
  ins.push(...Array.from({ length: 1000 }, () => randArgs(pr, R)));   // core1 style random (edge heavy)
  if (params.length <= 2) ins.push(...judgeEdges(pr), ...judge3Edges(pr));
  else {   // the two judge sets only handle 1-2 parameters: 3 parameters = every parameter over a wide boundary list with the others over a core list, plus all core triples, plus integers 0..70
    const core = [NaN, -0, 0, Infinity, -Infinity, 1, -1, 0.5, ...L.slice(0, 12)], wide = [...core, ...Array.from({ length: 71 }, (_, i) => i), ...L, 1e21, -1e21, 2 ** 53, 1e-300, 5e-324];
    for (let j = 0; j < params.length; j++) for (const v of wide) for (let k = 0; k < 12; k++) ins.push(params.map((_, q) => q === j ? v : core[R.int(core.length)]));
    for (const a of core) for (const b2 of core) for (const c of core) ins.push([a, b2, c]);
  }
  // every combination of the function's own constants and neighbours (when not too many)
  const base = [...new Set([...L, 0, 1, -1, NaN])].slice(0, 24); const dom = params.map(([, t]) => t === 'bool' ? [true, false] : base);
  if (dom.reduce((p, d) => p * d.length, 1) <= 20000) { let combos: V[][] = [[]]; for (const d of dom) combos = combos.flatMap(c => d.map(v => [...c, v])); ins.push(...combos); }
  const seen = new Set<string>(); const uins = ins.filter(a => { const k = a.map(ser).join('|'); if (seen.has(k)) return false; seen.add(k); return a.length === params.length; });
  const exp: string[] = []; let nOrigErr = 0;
  const pr2: Prog = { params, ret: pr.ret, body: inline(fns, b.e) };
  const jsf = JSF['f' + b.id];
  let badJs = 0, badCore = 0, firstJs: any = null, firstCore: any = null;
  const keep: V[][] = [];
  for (const a of uins) {
    let o: any; try { o = f(...a); } catch { nOrigErr++; continue; }
    const e = fmtOut(o, isB); exp.push(e); keep.push(a);
    lines.push(b.id + ' ' + a.map((v, j) => params[j][1] === 'bool' ? (v ? '1' : '0') : bits(v as number)).join(' ')); expectAll.push(e);
    const j = fmtOut(jsf(...a), isB); if (j !== e) { badJs++; if (!firstJs) firstJs = { in: a.map(x => typeof x === 'number' ? (Object.is(x, -0) ? '-0' : String(x)) : x), want: e, got: j }; }
    let c: string; try { c = fmtOut(runA(pr2, a), isB); } catch { c = 'ERR'; } if (c !== e) { badCore++; if (!firstCore) firstCore = { in: a.map(x => String(x)), want: e, got: c }; }
  }
  meta.push({ id: b.id, n: keep.length });
  detail[b.id] = { n: keep.length, nOrigErr, badJs, badCore, firstJs, firstCore };
}
// Python (real python, JS meaning kept by helper functions)
const PY = process.env.PYTHON ?? (process.env.LOCALAPPDATA + '/Programs/Python/Python312/python.exe');
const t0 = Date.now();
const run = spawnSync(PY, ['-I', HERE + '/out/rebuilt.py'], { input: lines.join('\n') + '\n', maxBuffer: 1 << 30, encoding: 'utf8' });
if (run.status !== 0) { console.log('PYTHON FAILED', run.stderr?.slice(0, 500)); process.exit(1); }
const got = run.stdout.split(String.fromCharCode(13)).join('').trim().split(String.fromCharCode(10));
console.log('python cases', lines.length, 'got', got.length, 'ms', Date.now() - t0);
if (got.length !== expectAll.length) { console.log('LENGTH MISMATCH'); process.exit(1); }
let pos = 0;
for (const m of meta) {
  let bad = 0, first: any = null;
  for (let i = 0; i < m.n; i++, pos++) if (got[pos] !== expectAll[pos]) { bad++; if (!first) first = { line: lines[pos], want: expectAll[pos], got: got[pos] }; }
  detail[m.id].badPy = bad; detail[m.id].firstPy = first;
}
// prover + structure
for (const b of built) {
  if (b.status !== 'built') continue;
  const r = byId.get(b.id)!; const names = r.sig.map((_: any, i: number) => 'p' + i);
  const params: [string, T][] = names.map((n: string, i: number) => [n, r.sig[i] === 'boolean' ? 'bool' : 'num']);
  const ret = (b.ret === 'bool' ? 'bool' : 'num') as T;
  const A: Prog = { params, ret, body: liftedToCore(r.obj.body, names) };
  const Bp: Prog = { params, ret, body: inline(fns, b.e) };
  const d = detail[b.id] ?? (detail[b.id] = {});
  const t = Date.now();
  d.orig = showE(A.body); d.rebuilt = showE(b.e); d.sameText = showE(A.body) === showE(b.e); d.usesCall = JSON.stringify(b.e).includes('"call"');
  try {
    const pv = tryProve(A, Bp);
    if (pv.equal) {
      d.verdict = 'PROVEN-EQUAL';
      const extra = Array.from({ length: 3000 }, () => randArgs(A, rng(99 + b.id))); const w = findWitness(A, Bp, extra);
      if (w) d.verdict = 'CONTRADICTION ' + w.map(showVal).join(';');
    } else { const w = findWitness(A, Bp); if (w && witnessOk(A, Bp, w)) { d.verdict = 'PROVEN-DIFFERENT'; d.witness = w.map(showVal).join(' ; '); } else d.verdict = 'UNKNOWN'; if (pv.err) d.why = pv.err; }
  } catch (e: any) { d.verdict = 'PROVER-ERROR'; d.why = String(e.message).slice(0, 120); }
  d.proveMs = Date.now() - t;
}
writeFileSync(HERE + '/out/check.json', JSON.stringify(detail));
const ids = Object.keys(detail);
const tot = (k: string) => ids.reduce((s, i) => s + (detail[i][k] ?? 0), 0);
console.log('functions checked', ids.length, 'cases per language', tot('n'), 'mismatch js', tot('badJs'), 'core', tot('badCore'), 'python', tot('badPy'));
const vc: any = {}; for (const i of ids) { const v = detail[i].verdict ?? '-'; vc[v] = (vc[v] ?? 0) + 1; } console.log('prover', vc);
