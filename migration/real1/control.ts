// real1/control.ts: must-fail control (R6). Plant small errors in the rebuilt programs (constant +-1, lt<->le, add<->sub, eq negated, if branches swapped).
// The prover judges each mutant against the original (PROVEN-DIFFERENT with a confirmed witness = truly different). The test inputs of the check
// (random + edge sets + own constants) must catch every truly different mutant.
import { writeFileSync, readFileSync } from 'node:fs';
import { rng, randArgs, ser, runA } from './tw/core1/core.ts';
import type { Prog, V, E, T } from './tw/core1/core.ts';
import { judgeEdges } from './tw/core1_fix/edges_judge.ts';
import { judge3Edges } from './tw/core1_fix2/judge3.ts';
import { tryProve } from './tw/equiv1/lib.ts';
import { findWitness, witnessOk, showVal } from './tw/equiv1/witness.ts';
import { loadRows, original, liftedToCore, inline, fmtOut, HERE } from './lib.ts';
import type { Fns } from './lib.ts';

const built: any[] = JSON.parse(readFileSync((process.env.BUILT ?? HERE + '/out/built_0.json'), 'utf8'));
const rows = loadRows().filter(r => r.obj); const byId = new Map(rows.map(r => [r.id, r]));
const fns: Fns = new Map(); for (const b of built) if (b.status === 'built') fns.set(b.id, { params: byId.get(b.id)!.sig.map((_: any, i: number) => ['p' + i, 'num']), body: b.e });
const paths = (e: E, p: number[] = [], out: number[][] = []): number[][] => { if (!Array.isArray(e)) return out; out.push(p); if (e[0] === 'lit' || e[0] === 'var') return out; e.forEach((x: any, i: number) => { if (Array.isArray(x)) paths(x, [...p, i], out); }); return out; };
const getAt = (e: any, p: number[]) => p.reduce((a, i) => a[i], e);
const clone = (e: any) => JSON.parse(JSON.stringify(e));
function mutate(e: E, R: ReturnType<typeof rng>): E | null {
  const c = clone(e); const ps = paths(c).filter(p => { const n = getAt(c, p); return n[0] === 'lit' || ['lt', 'le', 'add', 'sub', 'eq', 'if', 'mul', 'mod'].includes(n[0]); });
  if (!ps.length) return null; const p = ps[R.int(ps.length)]; const n = getAt(c, p);
  if (n[0] === 'lit') { const v = typeof n[1] === 'number' ? n[1] : (n[1] && typeof n[1] === 'object' && '$num' in n[1] ? Number(n[1].$num) : n[1]); if (typeof v === 'boolean') n[1] = !v; else if (typeof v === 'number' && Number.isFinite(v)) n[1] = v + (R.r() < 0.5 ? 1 : -1); else return null; }
  else if (n[0] === 'lt') n[0] = 'le'; else if (n[0] === 'le') n[0] = 'lt'; else if (n[0] === 'add') n[0] = 'sub'; else if (n[0] === 'sub') n[0] = 'add';
  else if (n[0] === 'mul') n[0] = 'add'; else if (n[0] === 'mod') n[0] = 'sub';
  else if (n[0] === 'eq') { const q = clone(n); n.length = 0; n.push('not', q); }
  else if (n[0] === 'if') { const t = n[2]; n[2] = n[3]; n[3] = t; }
  return c;
}
let made = 0, truly = 0, caught = 0, equivProven = 0, unknown = 0; const missed: any[] = []; const samples: any[] = [];
for (const b of built) {
  if (b.status !== 'built') continue;
  const r = byId.get(b.id)!; const names = r.sig.map((_: any, i: number) => 'p' + i);
  const params: [string, T][] = names.map((n: string, i: number) => [n, r.sig[i] === 'boolean' ? 'bool' : 'num']);
  const ret = (b.ret === 'bool' ? 'bool' : 'num') as T; const isB = b.ret === 'bool';
  const A: Prog = { params, ret, body: liftedToCore(r.obj.body, names) }; const f = original(r.src);
  const R = rng(31337 + b.id);
  const pr: Prog = { params, ret, body: ['lit', 0] };
  const ins: V[][] = [...Array.from({ length: 3000 }, () => randArgs(pr, R)), ...(params.length <= 2 ? [...judgeEdges(pr), ...judge3Edges(pr)] : [])];
  if (process.env.WITHLITS) { const L: number[] = []; const lw = (t: any) => { if (t.k === 'num' && Number.isFinite(t.v)) L.push(t.v - 1, t.v, t.v + 1, -t.v, t.v + 0.5); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') lw(t[k]); }; lw(r.obj.body); const bs = [...new Set([...L, 0, 1, -1, NaN])].slice(0, 24); let cm: V[][] = [[]]; for (const _ of params) cm = cm.flatMap(c => bs.map(v => [...c, v])); if (cm.length <= 20000) ins.push(...cm); }
  for (let m = 0; m < 3; m++) {
    const mut = mutate(b.e, R); if (!mut) continue; made++;
    const Bp: Prog = { params, ret, body: inline(fns, mut) };
    let verdict = 'UNKNOWN', wit = '';
    try { const pv = tryProve(A, Bp); if (pv.equal) verdict = 'PROVEN-EQUAL'; else { const w = findWitness(A, Bp); if (w && witnessOk(A, Bp, w)) { verdict = 'PROVEN-DIFFERENT'; wit = w.map(showVal).join(' ; '); } } } catch { verdict = 'ERROR'; }
    if (verdict === 'PROVEN-EQUAL') { equivProven++; continue; }
    if (verdict !== 'PROVEN-DIFFERENT') { unknown++; continue; }
    truly++;
    let hit = false; for (const a of ins) { let o: string; try { o = fmtOut(f(...a), isB); } catch { continue; } let c: string; try { c = fmtOut(runA(Bp, a), isB); } catch { c = 'ERR'; } if (c !== o) { hit = true; break; } }
    if (hit) caught++; else missed.push({ id: b.id, mutant: JSON.stringify(mut).slice(0, 120), witness: wit });
    if (samples.length < 5 && hit) samples.push({ id: b.id, mutant: JSON.stringify(mut).slice(0, 100) });
  }
}
const res = { made, trulyDifferent: truly, caught, proven_equal_mutants: equivProven, unknown, missed, samples };
writeFileSync(HERE + '/out/control.json', JSON.stringify(res, null, 1));
console.log('control: mutants', made, 'truly different (prover+witness)', truly, 'caught by the check inputs', caught, 'missed', missed.length, 'equivalent mutants', equivProven, 'unknown', unknown);
