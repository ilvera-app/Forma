// COPY of toyworld/core1/enumerate.ts (same builder) with ONE change: it can collect up to K matching programs
// (that differ on the unlabeled inputs inputs[nEx..]) instead of stopping at the first. K=1 gives exactly the old behaviour.
// After the first match it spends at most EXTRA more candidates looking for others.
import { evalA, same, ser, tkey, teq, LN, LS, LR, REC, NUMLIT, STRLIT, litOf, randVal, rng, BODYMAX } from '../core1/core.ts';
import type { T, V, E, Env } from '../core1/core.ts';

export type Prop = { name: string; test: (env: Env, out: V) => boolean };
export type Spec = {
  params: [string, T][]; ret: T;
  inputs: Env[];          // all inputs the builder evaluates on
  nEx: number;            // inputs[0..nEx) have known outputs
  outs: V[];              // outputs of the examples (length nEx); undefined entry = don't care
  props: Prop[];          // pointwise properties that must hold on ALL inputs (F2)
  banned: Set<string>;
  types?: T[]; extraNums?: number[];   // REAL1: restrict to these types; extra numeric leaf constants (found from behaviour)
  lib?: { name: string; ptypes: T[]; ret: T; fn: (...a: any[]) => V }[];   // LONG1: library functions the result may call (only top level, not inside lambdas)
};
export type Built = { e: E | null; cands: number; why?: string; size?: number; all: { e: E; size: number }[] };

let EXTRA_NUMS: number[] = [];
export const setExtraNums = (a: number[]) => { EXTRA_NUMS = a; };
const TYPES: T[] = ['num', 'bool', 'str', LN, LS, REC, LR];
const ELEMS: T[] = ['num', 'str', REC];
type Ent = { e: E; v: V[] };
type Prod = { res: T; kids: T[]; make: (k: E[]) => E };
const P = (res: T, kids: T[], make: (k: E[]) => E): Prod => ({ res, kids, make });
const PRODS: Prod[] = [];
for (const o of ['add', 'sub', 'mul', 'div', 'mod']) PRODS.push(P('num', ['num', 'num'], k => [o, ...k]));
PRODS.push(P('num', ['num'], k => ['neg', k[0]]), P('num', ['num'], k => ['floor', k[0]]), P('num', ['str'], k => ['slen', k[0]]), P('num', ['str', 'str'], k => ['sindex', ...k]));
for (const l of [LN, LS, LR]) PRODS.push(P('num', [l], k => ['llen', k[0]]));
PRODS.push(P('num', [LN, 'num', 'num'], k => ['lget', ...k]), P('num', [REC], k => ['get', k[0], 'a']));
for (const u of ['num', 'str'] as T[]) for (const o of ['lt', 'le']) PRODS.push(P('bool', [u, u], k => [o, ...k]));
for (const u of ['num', 'str', 'bool'] as T[]) PRODS.push(P('bool', [u, u], k => ['eq', ...k]));
PRODS.push(P('bool', ['bool'], k => ['not', k[0]]), P('bool', ['bool', 'bool'], k => ['and', ...k]), P('bool', ['bool', 'bool'], k => ['or', ...k]));
PRODS.push(P('str', ['str', 'str'], k => ['cat', ...k]), P('str', ['str', 'num', 'num'], k => ['slice', ...k]), P('str', ['str', 'num'], k => ['sat', ...k]));
PRODS.push(P('str', [LS, 'num', 'str'], k => ['lget', ...k]), P('str', [REC], k => ['get', k[0], 'b']));
for (const el of ELEMS) { const l: T = { list: el }; PRODS.push(P(l, [el], k => ['list', el, k[0]]), P(l, [l, l], k => ['lcat', ...k])); }
PRODS.push(P(REC, ['num', 'str'], k => ['rec', [['a', k[0]], ['b', k[1]]]]), P(REC, [LR, 'num', REC], k => ['lget', ...k]));
for (const t of TYPES) PRODS.push(P(t, ['bool', t, t], k => ['if', ...k]));
// fast value functions for each production (same meaning as evalA: we call evalA on a template with child values bound)
const VARS = ['_0', '_1', '_2'].map(n => ['var', n]);
// (speed: the simple ideas get direct functions; any disagreement with evalA would show up as "built program does not meet
//  its own wish" in the judge, which re-runs every result with evalA and with the printed JavaScript)
const FAST: { [k: string]: (v: any[]) => V } = {
  add: v => v[0] + v[1], sub: v => v[0] - v[1], mul: v => v[0] * v[1], div: v => v[0] / v[1], mod: v => v[0] % v[1], neg: v => -v[0], floor: v => Math.floor(v[0]),
  not: v => !v[0], and: v => v[0] ? v[1] : false, or: v => v[0] ? true : v[1], if: v => v[0] ? v[1] : v[2], cat: v => v[0] + v[1], slen: v => v[0].length, llen: v => v[0].length,
  lcat: v => [...v[0], ...v[1]], list: v => [v[0]], rec: v => ({ a: v[0], b: v[1] }),
};
const OPS = PRODS.map(p => {
  const tpl = p.make(VARS.slice(0, p.kids.length));
  if (tpl[0] in FAST) return FAST[tpl[0]];
  if (tpl[0] === 'get') { const f = tpl[2]; return (v: any[]) => v[0][f]; }
  return (vs: V[]) => { const env: Env = {}; for (let i = 0; i < vs.length; i++) env['_' + i] = vs[i]; return evalA(tpl, env); };
});

function leaves(t: T, params: [string, T][], banned: Set<string>, extra: [string, T][] = []): E[] {
  const r: E[] = [];
  for (const [n, u] of [...params, ...extra]) if (teq(u, t) && !banned.has(n)) r.push(['var', n]);
  if (t === 'num') for (const v of [...NUMLIT, ...EXTRA_NUMS]) r.push(litOf(v));
  if (t === 'str') for (const v of STRLIT) r.push(litOf(v));
  if (t === 'bool') r.push(['lit', true], ['lit', false]);
  if (typeof t === 'object' && 'list' in t) r.push(['list', t.list]);
  return r;
}
// lambda bodies: all non-lambda expressions up to BODYMAX nodes over the params + the lambda variables, kept once per behaviour on probes
const bodyCache = new Map<string, E[]>();
function bodies(res: T, params: [string, T][], banned: Set<string>, lam: [string, T][], probeSeed: number): E[] {
  const key = tkey(res) + '|' + params.map(p => p[0] + tkey(p[1])).join(',') + '|' + [...banned].join(',') + '|' + lam.map(p => p[0] + tkey(p[1])).join(',');
  const hit = bodyCache.get(key); if (hit) return hit;
  const R = rng(probeSeed);
  const probes: Env[] = [];
  for (let i = 0; i < 48; i++) { const env: Env = {}; for (const [n, u] of [...params, ...lam]) env[n] = randVal(u, R); probes.push(env); }
  const bank = new Map<string, Ent[][]>(); const seen = new Map<string, Set<string>>();
  for (const t of TYPES) { bank.set(tkey(t), [[], []]); seen.set(tkey(t), new Set()); }
  const add = (t: T, s: number, e: E) => {
    const v = probes.map(env => evalA(e, env)); const k = v.map(ser).join('|');
    const S = seen.get(tkey(t))!; if (S.has(k)) return; S.add(k);
    const b = bank.get(tkey(t))!; (b[s] ??= []).push({ e, v });
  };
  for (const t of TYPES) for (const e of leaves(t, params, banned, lam)) add(t, 1, e);
  for (let s = 2; s <= BODYMAX; s++) for (const p of PRODS) {
    const n = p.kids.length; if (n > s - 1) continue;
    const combos = n === 1 ? [[s - 1]] : n === 2 ? Array.from({ length: s - 2 }, (_, i) => [i + 1, s - 2 - i]) : s - 1 === 3 ? [[1, 1, 1]] : [];
    for (const c of combos) {
      const lists = p.kids.map((t, i) => bank.get(tkey(t))![c[i]] ?? []);
      if (lists.some(l => !l.length)) continue;
      if (n === 1) for (const a of lists[0]) add(p.res, s, p.make([a.e]));
      else if (n === 2) for (const a of lists[0]) for (const b of lists[1]) add(p.res, s, p.make([a.e, b.e]));
      else for (const a of lists[0]) for (const b of lists[1]) for (const d of lists[2]) add(p.res, s, p.make([a.e, b.e, d.e]));
    }
  }
  const out: E[] = []; const b = bank.get(tkey(res))!; for (const lev of b) if (lev) for (const x of lev) out.push(x.e);
  bodyCache.set(key, out); return out;
}

export function enumerateMulti(spec: Spec, cap = 60000, smax = 8, K = 1, EXTRA = 20000, probeSeed = 4242): Built {
  const { inputs, nEx, outs, props, params, ret, banned } = spec;
  const LIB = spec.lib ?? [];
  const types: T[] = spec.types ?? TYPES; const okT = new Set(types.map(tkey)); setExtraNums(spec.extraNums ?? []);
  const allP: Prod[] = [...PRODS, ...LIB.map(l => P(l.ret, l.ptypes, k => ['call', l.name, ...k]))];
  const allO = [...OPS, ...LIB.map(l => (v: V[]) => { try { return l.fn(...v); } catch { return NaN; } })];
  const keep = allP.map(p => okT.has(tkey(p.res)) && p.kids.every(k => okT.has(tkey(k))));
  const prods: Prod[] = allP.filter((_, i) => keep[i]); const ops = allO.filter((_, i) => keep[i]);
  const NI = inputs.length;
  const bank = new Map<string, Ent[][]>(); const seen = new Map<string, Set<string>>();
  for (const t of types) { bank.set(tkey(t), []); seen.set(tkey(t), new Set()); }
  let cands = 0; let found: E | null = null; let foundSize = 0; const all: { e: E; size: number }[] = []; let stopAt = Infinity;
  const RK = tkey(ret);
  const matches = (v: V[]) => {
    for (let i = 0; i < nEx; i++) if (outs[i] !== undefined && !same(v[i], outs[i])) return false;
    for (const pr of props) for (let i = 0; i < NI; i++) if (!pr.test(inputs[i], v[i])) return false;
    return true;
  };
  class Stop extends Error {}
  const offer = (t: T, s: number, e: E, v: V[]) => {
    cands++;
    const tk = tkey(t); const k = v.map(ser).join('|');
    const S = seen.get(tk)!; if (S.has(k)) { if (cands > cap) throw new Stop(); return; } S.add(k);
    const b = bank.get(tk)!; (b[s] ??= []).push({ e, v });
    if (tk === RK && matches(v)) { if (!found) { found = e; foundSize = s; stopAt = cands + EXTRA; } all.push({ e, size: s }); if (all.length >= K) throw new Stop(); }
    if (cands > stopAt) throw new Stop();
    if (cands > cap) throw new Stop();
  };
  const lamBodies = (res: T, lam: [string, T][]) => bodies(res, params, banned, lam, probeSeed);
  try {
    for (const t of types) for (const e of leaves(t, params, banned)) offer(t, 1, e, inputs.map(env => evalA(e, env)));
    for (let s = 2; s <= smax; s++) {
      for (let pi = 0; pi < prods.length; pi++) {
        const p = prods[pi], op = ops[pi], n = p.kids.length;
        if (n > s - 1) continue;
        const get = (t: T, z: number) => bank.get(tkey(t))![z] ?? [];
        if (n === 1) { for (const a of get(p.kids[0], s - 1)) offer(p.res, s, p.make([a.e]), a.v.map(x => op([x]))); continue; }
        if (n === 2) {
          for (let i = 1; i <= s - 2; i++) { const A = get(p.kids[0], i), B = get(p.kids[1], s - 1 - i); if (!A.length || !B.length) continue;
            for (const a of A) for (const b of B) { const v: V[] = new Array(NI); for (let q = 0; q < NI; q++) v[q] = op([a.v[q], b.v[q]]); offer(p.res, s, p.make([a.e, b.e]), v); } }
          continue;
        }
        for (let i = 1; i <= s - 3; i++) for (let j = 1; j <= s - 2 - i; j++) {
          const k = s - 1 - i - j; const A = get(p.kids[0], i), B = get(p.kids[1], j), C = get(p.kids[2], k); if (!A.length || !B.length || !C.length) continue;
          for (const a of A) for (const b of B) for (const c of C) { const v: V[] = new Array(NI); for (let q = 0; q < NI; q++) v[q] = op([a.v[q], b.v[q], c.v[q]]); offer(p.res, s, p.make([a.e, b.e, c.e]), v); }
        }
      }
      // lambdas: map, filter, fold.  size = 1 + list + body (+ init for fold)
      for (const e1 of (spec.types ? [] as T[] : ELEMS)) {
        const L1: T = { list: e1 }; const Ls = bank.get(tkey(L1))!;
        for (let bs = 1; bs <= Math.min(BODYMAX, s - 2); bs++) {
          const lsz = s - 1 - bs; const lists = Ls[lsz] ?? []; if (!lists.length) continue;
          for (const e2 of ELEMS) {
            const bodiesM = lamBodies(e2, [['el', e1]]).filter(b => sz(b) === bs);
            for (const l of lists) for (const b of bodiesM) {
              const v = l.v.map((lv, q) => (lv as V[]).map(x => evalA(b, { ...inputs[q], el: x })));
              offer({ list: e2 }, s, ['map', l.e, 'el', b], v);
            }
          }
          const bodiesF = lamBodies('bool', [['el', e1]]).filter(b => sz(b) === bs);
          for (const l of lists) for (const b of bodiesF) {
            const v = l.v.map((lv, q) => (lv as V[]).filter(x => evalA(b, { ...inputs[q], el: x })));
            offer(L1, s, ['filter', l.e, 'el', b], v);
          }
        }
        for (const tr of ['num', 'str', 'bool'] as T[]) {
          const Is = bank.get(tkey(tr))!;
          for (let bs = 1; bs <= Math.min(BODYMAX, s - 3); bs++) {
            const bodiesR = lamBodies(tr, [['acc', tr], ['el', e1]]).filter(b => sz(b) === bs);
            if (!bodiesR.length) continue;
            for (let lsz = 1; lsz <= s - 2 - bs; lsz++) {
              const isz = s - 1 - bs - lsz; const lists = Ls[lsz] ?? [], inits = Is[isz] ?? []; if (!lists.length || !inits.length) continue;
              for (const l of lists) for (const ini of inits) for (const b of bodiesR) {
                const v = l.v.map((lv, q) => { let acc = ini.v[q]; for (const x of lv as V[]) acc = evalA(b, { ...inputs[q], acc, el: x }); return acc; });
                offer(tr, s, ['fold', l.e, ini.e, 'acc', 'el', b], v);
              }
            }
          }
        }
      }
    }
  } catch (err) { if (!(err instanceof Stop)) throw err; }
  if (found) return { e: found, cands, size: foundSize, all };
  return { e: null, cands, why: cands > cap ? 'out of time' : 'none up to size ' + smax, all };
}
function sz(e: E): number { // node count, same rule as core.size (lambda binders not counted)
  if (e[0] === 'lit' || e[0] === 'var') return 1;
  if (e[0] === 'list') return 1 + e.slice(2).reduce((s: number, x: E) => s + sz(x), 0);
  if (e[0] === 'rec') return 1 + (e[1] as [string, E][]).reduce((s, [, x]) => s + sz(x), 0);
  if (e[0] === 'get') return 1 + sz(e[1]);
  return 1 + e.slice(1).filter((x: any) => Array.isArray(x)).reduce((s: number, x: E) => s + sz(x), 0);
}
