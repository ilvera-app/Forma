import { build, progToJS, runProgA, ckey, ser, lits, tag } from './dyn.ts';
import type { V, Cell, Row } from './dyn.ts';
import { FUNCS } from './funcs.ts';
import * as fs from 'fs';
let seed = 12345; const rnd = () => { seed = (seed * 1664525 + 1013904223) >>> 0; return seed / 4294967296; };
const ri = (n: number) => Math.floor(rnd() * n); const pick = <T>(a: T[]): T => a[ri(a.length)];
const NUME: V[] = [0, -0, 1, -1, 0.5, -0.5, 2, 3, 10, 17, 18, 19, 100, 150, 151, NaN, Infinity, -Infinity, 7];
const STRE: V[] = ['', 'a', 'ab', 'abc', 'hello', '12', '{"a":1}', '[1,2]', 'null', '{"b":"x"}', '"s"', '{', ' '];
const LISTE: V[] = [[], [1], [1, 2, 3], [-1, 0, NaN], [5, 5], [2, 4, 6, 8]];
const RECE: V[] = [{}, { a: 1 }, { a: undefined }, { b: 'x' }, { a: 2, b: 'hey' }, { a: 0 }, { b: undefined }, { a: -3, b: '' }];
const edges = (t: string): V[] => t === 'null' ? [null] : t === 'undef' ? [undefined] : t === 'bool' ? [true, false] : t === 'num' ? NUME : t === 'str' ? STRE : t === 'list' ? LISTE : RECE;
const randOf = (t: string): V => {
  switch (t) {
    case 'null': return null; case 'undef': return undefined; case 'bool': return rnd() < 0.5;
    case 'num': { const r = rnd(); return r < 0.5 ? ri(260) - 40 : r < 0.7 ? Math.round((rnd() * 200 - 20) * 100) / 100 : pick(NUME); }
    case 'str': { const r = rnd(); if (r < 0.3) return pick(STRE); let s = ''; for (let i = ri(9); i > 0; i--) s += pick(['a', 'b', ' ', '1', 'x', '"', '{']); return s; }
    case 'list': { const l: V[] = []; for (let i = ri(6); i > 0; i--) l.push(rnd() < 0.8 ? ri(20) - 5 : pick(NUME)); return l; }
    default: { const o: any = {}; if (rnd() < 0.7) o.a = rnd() < 0.8 ? ri(10) - 3 : undefined; if (rnd() < 0.7) o.b = rnd() < 0.8 ? pick(['', 'x', 'hey', 'longer str']) : undefined; return o; }
  }
};
const oracle = (fn: Function, inp: V[]): Cell => { try { return { k: 0, v: fn(...inp) }; } catch (e: any) { return { k: 1, e: e.name + ': ' + e.message }; } };
const same = (a: Cell, b: Cell) => ckey(a) === ckey(b);
const cross = (doms: string[][], per: number): V[][] => { // edge cross, capped per tag tuple
  let combos: string[][] = [[]]; for (const d of doms) combos = combos.flatMap(c => d.map(t => [...c, t]));
  const out: V[][] = [];
  for (const c of combos) {
    let rows: V[][] = [[]]; for (const t of c) rows = rows.flatMap(r => edges(t).map(v => [...r, v]));
    // shuffle & cap
    for (let i = rows.length - 1; i > 0; i--) { const j = ri(i + 1); [rows[i], rows[j]] = [rows[j], rows[i]]; }
    out.push(...rows.slice(0, per));
    for (let i = 0; i < 12; i++) out.push(c.map(randOf));
  }
  return out;
};
const dedupe = (rows: V[][]) => { const s = new Set<string>(); return rows.filter(r => { const k = r.map(ser).join('|'); if (s.has(k)) return false; s.add(k); return true; }); };
// probe questions from constants in the program: at each constant c ask num c-1,c,c+1, c+-0.5, string/list lengths c-1,c,c+1
function probes(prog: any, base: V[][], doms: string[][]): V[][] {
  const cs = new Set<number>(); for (const s of prog.subs) for (const l of lits(s.e)) if (typeof l === 'number' && Number.isFinite(l)) cs.add(l);
  const out: V[][] = [];
  for (let pi = 0; pi < doms.length; pi++) for (const c of cs) for (const d of [-1, -0.5, 0, 0.5, 1]) for (const t of doms[pi]) {
    const vals: V[] = t === 'num' ? [c + d] : (t === 'str' && Number.isInteger(c + d) && c + d >= 0 && c + d < 40) ? ['x'.repeat(c + d)] : (t === 'list' && Number.isInteger(c + d) && c + d >= 0 && c + d < 40) ? [new Array(c + d).fill(1)] : [];
    for (const v of vals) for (let k = 0; k < 3; k++) { const b = base[ri(base.length)].slice(); const q = doms.map((dd, j) => j === pi ? v : (dd.includes(tag(b[j])) ? b[j] : randOf(dd[0]))); out.push(q); }
  }
  return out;
}
const res: any[] = []; const t0 = Date.now();
const only = process.argv[2];
const shard = process.env.SHARD ? process.env.SHARD.split('/').map(Number) : null;
let fi = -1;
for (const F of FUNCS) {
  fi++; if (shard && fi % shard[1] !== shard[0]) continue;
  if (only && F.name !== only) continue;
  const fn = new Function('return ' + F.src)();
  const pn = F.doms.map((_, i) => 'p' + i);
  let train = dedupe(cross(F.doms, 14));
  let rows: Row[] = train.map(inp => ({ inp, out: oracle(fn, inp) }));
  let result: any = { name: F.name, status: '', rounds: 0 };
  let prog: any = null; const tb = Date.now();
  for (let round = 1; round <= 5; round++) {
    result.rounds = round;
    const b = build(rows, pn);
    if (!b.prog) { result.status = "can't"; result.why = b.fails.slice(0, 3).map(x => x.tags.join('/') + ': ' + x.why).join('; '); result.nfail = b.fails.length; break; }
    prog = b.prog;
    // edge questions from the program's constants, then check the answers
    const qs = dedupe(probes(prog, train, F.doms)); let newBad = 0;
    for (const q of qs) { const o = oracle(fn, q); if (!same(o, runProgA(prog, q))) { rows.push({ inp: q, out: o }); newBad++; } }
    // counterexample search: random queries (training seed stream; the final check below uses a later, different stream)
    for (let i = 0; i < 500; i++) { const q = F.doms.map(d => randOf(pick(d))); const o = oracle(fn, q); if (!same(o, runProgA(prog, q))) { rows.push({ inp: q, out: o }); newBad++; } }
    result.probes = (result.probes ?? 0) + qs.length + 500;
    if (newBad === 0) { result.status = 'built'; break; }
    result.status = 'probe-mismatch';
  }
  result.ms = Date.now() - tb; result.trainRows = rows.length;
  if (prog && result.status !== "can't") {
    // final check vs original on held-out inputs, evaluator A and evaluator B (printed JS)
    const js = progToJS(prog, 'rb'); const rb = new Function('return ' + js)();
    const held: V[][] = [];
    for (let i = 0; i < 1500; i++) held.push(F.doms.map(d => randOf(pick(d))));
    let combos: string[][] = [[]]; for (const d of F.doms) combos = combos.flatMap(c => d.map(t => [...c, t]));
    for (const c of combos) { const lists = c.map(t => edges(t)); const mx = 400; for (let i = 0; i < mx && i < lists.reduce((a, l) => a * l.length, 1); i++) held.push(lists.map(l => pick(l))); }
    let bad = 0, badB = 0, thrown = 0, thrOk = 0, ex: any = null;
    for (const q of held) {
      const o = oracle(fn, q); const a = runProgA(prog, q); let bq = oracle(rb, q);
      if (o.k === 1) { thrown++; if (same(o, a)) thrOk++; }
      if (!same(o, a)) { bad++; if (!ex) ex = { input: q.map(ser), orig: ckey(o), rebuilt: ckey(a) }; }
      if (!same(o, bq)) badB++;
    }
    result.held = held.length; result.wrongA = bad; result.wrongB = badB; result.throwCases = thrown; result.throwMatch = thrOk; result.ex = ex;
    result.status = (bad === 0 && badB === 0) ? 'BUILT' : 'WRONG';
    result.js = js; result.subs = prog.subs.length;
  }
  res.push(result);
  console.log(F.name.padEnd(16), result.status.padEnd(8), 'r' + result.rounds, 'ms' + result.ms, result.held ? `held ${result.held} wrongA ${result.wrongA} wrongB ${result.wrongB} throws ${result.throwMatch}/${result.throwCases}` : (result.why ?? '').slice(0, 150));
}
fs.writeFileSync(only ? 'results_' + only + '.json' : shard ? 'results_s' + shard[0] + '.json' : 'results.json', JSON.stringify(res, null, 1));
console.log('total s', (Date.now() - t0) / 1000);
