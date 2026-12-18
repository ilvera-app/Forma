// usage: node run.ts <shard> <nshards> [only-name]   -> results/res_<shard>.jsonl
import { writeFileSync, appendFileSync, mkdirSync } from 'fs';
import { rng, randVal } from './core.ts';
import { oracleOf, interpOf, compileF, randStub, sameObs, isFn, observe, ser } from './ff.ts';
import type { Prog, Row, V, PT, FnT, E } from './ff.ts';
import { build, tyOf } from './build.ts';
import type { Done } from './build.ts';
import { PROGS } from './progs.ts';

const toCore = (t: any): any => typeof t === 'string' ? (t[0] === 'L' ? { list: t === 'LN' ? 'num' : t === 'LS' ? 'str' : 'bool' } : t) : t;
const num = (R: any): number => R.r() < 0.7 ? R.int(10) - 3 : randVal('num', R);
function val(t: any, R: any): V {
  t = toCore(t);
  if (t === 'num') return num(R);
  if (typeof t === 'object' && 'list' in t) { const n = R.r() < 0.15 ? 0 : 1 + R.int(4); return Array.from({ length: n }, () => val(t.list, R)); }
  return randVal(t, R);
}
function genRow(p: Prog, R: any, kind: 'plain' | 'single' | 'seq'): Row {
  const inp: V[] = p.params.map(([, t]) => isFn(t) ? null : val(t, R));
  const flat = inp.flatMap(x => Array.isArray(x) ? x : [x]).filter(x => x !== null);
  p.params.forEach(([, t], i) => { if (isFn(t)) inp[i] = randStub(t, R, flat); });
  const row: Row = { inp };
  if (isFn(p.ret)) {
    const mkp = () => (p.ret as FnT).fn.map(t => val(t, R));
    if (kind === 'single') row.probes = [mkp()];
    else { const a = mkp(), b = mkp(); row.probes = [a, b, a, b]; }
  }
  return row;
}
const genRows = (p: Prog, R: any, n: number): Row[] => Array.from({ length: n }, (_, i) => genRow(p, R, isFn(p.ret) ? (i % 3 === 2 ? 'seq' : 'single') : 'plain'));

function mutants(e: E, R: any): E[] {
  const out: E[] = [];
  const paths: number[][] = [];
  const walk = (x: any, path: number[]) => { if (!Array.isArray(x) || typeof x[0] !== 'string') return; paths.push(path); x.forEach((c: any, i: number) => { if (i > 0) walk(c, [...path, i]); }); };
  walk(e, []);
  const at = (x: any, path: number[]): any => path.reduce((a, i) => a[i], x);
  const clone = (x: any) => JSON.parse(JSON.stringify(x, (k, v) => typeof v === 'number' && !Number.isFinite(v) ? { $num: String(v) } : v));
  for (const pth of paths) {
    const node = at(e, pth); const set = (nn: any) => { const c = clone(e); if (pth.length === 0) return nn; at(c, pth.slice(0, -1))[pth[pth.length - 1]] = nn; return c; };
    const swap: any = { and: 'or', or: 'and', lt: 'le', le: 'lt', add: 'sub', sub: 'add', any: 'all', all: 'any', mul: 'add' };
    if (swap[node[0]]) out.push(set([swap[node[0]], ...node.slice(1)]));
    if (node[0] === 'call' && node.length === 4) out.push(set([node[0], node[1], node[3], node[2]]));
    if (node[0] === 'call' && node.length === 3 && node[2][0] === 'call') out.push(set([node[0], node[1], node[2][2]]));  // drop an inner call
    if (node[0] === 'seq') out.push(set(node[2]));
    if (node[0] === 'if') out.push(set(['if', node[1], node[3], node[2]]));
    if (node[0] === 'lit' && typeof node[1] === 'number') out.push(set(['lit', node[1] + 1]));
    if (node[0] === 'not') out.push(set(node[1]));
  }
  return out;
}

const shard = Number(process.argv[2] ?? 0), ns = Number(process.argv[3] ?? 1), only = process.argv[4];
mkdirSync('results', { recursive: true });
const outf = `results/res${process.env.TAG ?? ""}_${shard}.jsonl`; writeFileSync(outf, '');
let idx = -1;
for (const p of PROGS) {
  idx++; if (idx % ns !== shard) continue; if (only && !only.split(",").includes(p.name)) continue;
  const t0 = Date.now(); const oracle = oracleOf(p);
  const R = rng(1000 + idx), R2 = rng(5000 + idx), R3 = rng(900000 + idx);
  const mkDone = (rows: Row[]): Done[] => rows.map(row => ({ row, obs: oracle(row) }));
  let done = mkDone(genRows(p, R, 28));
  let built: E | null = null, why = '', rounds = 0;
  for (; rounds < 5; rounds++) {
    const b = build(p.params, p.ret, done, { smaxBody: 6, smaxTop: 8, cap: Number(process.env.CAPN ?? 120000), deadline: Date.now() + 22000 });
    if (!b.prog) { why = b.why; built = null; break; }
    built = b.prog;
    // questions to the old program: fresh rows; failures become new wish rows
    const run = interpOf(p.params, p.ret, built); const q = genRows(p, R2, 300);
    const bad = q.filter(r => !sameObs(run(r), oracle(r)));
    if (bad.length === 0) break;
    done = [...done, ...mkDone(bad.slice(0, 6))]; built = null; why = 'questions kept finding differences';
  }
  // judge: independent seed, 1500 rows; A and B (real JS) of the built program both compared with the original
  let verdict = 'cant', nBad = 0, nBadB = 0, mutCaught = 0, mutTotal = 0, ex = '';
  if (built) {
    const J = genRows(p, R3, 1500);
    const runA = interpOf(p.params, p.ret, built);
    const fB = compileF(p.params, built);
    const runB = (row: Row) => observe(p.params, p.ret, fB, row);
    for (const r of J) { const o = oracle(r); if (!sameObs(runA(r), o)) nBad++; if (!sameObs(runB(r), o)) nBadB++; }
    verdict = nBad === 0 && nBadB === 0 ? 'built_right' : 'WRONG';
    const J2 = J.slice(0, 500);
    for (const m of mutants(built, R3).slice(0, 25)) {
      let ok = true; try { const rm = interpOf(p.params, p.ret, m); mutTotal++; if (J2.some(r => !sameObs(rm(r), oracle(r)))) mutCaught++; } catch { mutTotal--; }
    }
  }
  const rec = { name: p.name, kind: isFn(p.ret) ? 'fn-out' : p.params.some(([, t]) => isFn(t)) ? 'fn-in' : 'plain', verdict, rounds: rounds + 1, rows: done.length, why: verdict === 'cant' ? why : '', nBad, nBadB, mutCaught, mutTotal, ms: Date.now() - t0, built: built ? JSON.stringify(built) : '', orig: p.body ? JSON.stringify(p.body) : p.raw };
  appendFileSync(outf, JSON.stringify(rec) + '\n');
  console.log(p.name, verdict, rounds + 1, `${Date.now() - t0}ms`, why.slice(0, 80));
}
