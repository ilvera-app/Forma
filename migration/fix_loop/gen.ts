// split1/gen.ts: the top-down GENERATOR. From ONE root wish, level by level, the learned model proposes the idea at every open wish;
// core1's split rules derive the child wishes; children that must come from "known pieces" (siblings, forward-only parts) are filled from a small
// bottom-up bank (pieces of up to 3-4 nodes) and ranked by the model's predicted size of the derived child wish (look-ahead); leaves (var/lit) by exact match.
// Every derived child is kernel-checked (core1 composeCheck; jointCheck for nodes with 2+ derived children). k = moves tried per wish; check budget; visible "can't".
import { evalA, same, ser, tkey, teq, rng, randVal, size, LN, LS, LR, REC, NUMLIT, STRLIT, IDEAS } from '../toyworld/core1/core.ts';
import type { E, V, Env, T, R } from '../toyworld/core1/core.ts';
import { rule, composeCheck, meets } from '../toyworld/core1/split.ts';
import type { Entry, ChildWish } from '../toyworld/core1/split.ts';
import { constExpr } from '../toyworld/data1/lib.ts';
import { encodeWish, NROWS, RF, dflt, pickRows } from './enc.ts';
import type { Wish, Ctx } from '../toyworld/split1/enc.ts';
import { forward } from './model.ts';
import { FastNet, serC, entKey } from './fastfwd.ts';
import type { Model, Out } from './model.ts';
import { annotate } from '../toyworld/data1/fast.ts';
import type { Tpl } from './lib.ts';
import type { Ann } from '../toyworld/data1/fast.ts';
import { readFileSync } from 'node:fs';

// ---------------- combo1 switches (one process = one config) ----------------
export const CFG: { bu: boolean; lib: Tpl[] | null; value: 'off' | 'ph' | 'learned'; valueFile: string; cache: boolean; libPos: number; reviewRounds: number; reviewFix: number; draft: 'top' | 'sketch' } =
  { bu: false, lib: null, value: 'off', valueFile: '', cache: false, libPos: 1, reviewRounds: 0, reviewFix: 3, draft: 'top' };
export const setPath = (e: E, path: number[], s: E) => { let x = e; for (let i = 0; i < path.length - 1; i++) x = x[0] === 'rec' ? x[1][path[i] - 1][1] : x[path[i]]; const c = path[path.length - 1]; if (x[0] === 'rec') x[1][c - 1][1] = s; else x[c] = s; };
const getAt = (e: E, path: number[]): E => { let x = e; for (const c of path) x = x[0] === 'rec' ? x[1][c - 1][1] : x[c]; return x; };

const ANY: Entry = { k: 'any' };
const ELEMS: T[] = ['num', 'str', REC];
const TYPES: T[] = ['num', 'bool', 'str', LN, LS, REC, LR];
const PH: E = ['var', '__ph'];
const isList = (t: T): t is { list: T } => typeof t === 'object' && 'list' in t;
export type Stats = { checks: number; looks: number; maxDepth: number; moves: number; cant: string | null; kUsed: number; ms: number };

// ---------------- bank of small pieces ----------------
type Ent = { e: E; v: V[]; sz: number };
type Bank = Map<string, Ent[]>;
const OPS3: { res: T; kids: T[]; make: (k: E[]) => E }[] = [];
const P3 = (res: T, kids: T[], make: (k: E[]) => E) => OPS3.push({ res, kids, make });
for (const o of ['add', 'sub', 'mul', 'div', 'mod']) P3('num', ['num', 'num'], k => [o, ...k]);
P3('num', ['str', 'str'], k => ['sindex', ...k]);
for (const u of ['num', 'str'] as T[]) for (const o of ['lt', 'le']) P3('bool', [u, u], k => [o, ...k]);
for (const u of ['num', 'str', 'bool'] as T[]) P3('bool', [u, u], k => ['eq', ...k]);
P3('bool', ['bool', 'bool'], k => ['and', ...k]); P3('bool', ['bool', 'bool'], k => ['or', ...k]);
P3('str', ['str', 'str'], k => ['cat', ...k]); P3('str', ['str', 'num'], k => ['sat', ...k]);
for (const l of [LN, LS, LR]) P3(l, [l, l], k => ['lcat', ...k]);
P3(REC, ['num', 'str'], k => ['rec', [['a', k[0]], ['b', k[1]]]]);
const bankCache = new Map<string, Bank>();
export function instT(tpl: E, names: string[], hole?: { slot: number; ph: E }): E {   // template -> expression: slot i -> variable names[i] (hole slot -> ph)
  const go = (x: E): E => x[0] === 'var' ? (x[1][0] === "$" && x[1].length > 1 && !isNaN(Number(x[1].slice(1))) ? (() => { const i = Number(x[1].slice(1)); return hole && hole.slot === i ? hole.ph : ['var', names[i]]; })() : x) : x[0] === 'lit' ? x : Array.isArray(x) ? x.map(y => Array.isArray(y) ? go(y) : y) : x;
  return go(JSON.parse(JSON.stringify(tpl)));
}
export function buildBank(ctx: Ctx, envs: Env[]): Bank {
  const ckey = (CFG.bu ? 'U' : '') + (CFG.lib ? 'L' : '') + ctx.map(([n, t]) => n + tkey(t)).join(',') + '|' + envs.map(e => ctx.map(([n]) => ser(e[n])).join(';')).join('/');
  const hit = bankCache.get(ckey); if (hit) return hit;
  const bank: Bank = new Map(); const seen = new Map<string, Set<string>>();
  for (const t of TYPES) { bank.set(tkey(t), []); seen.set(tkey(t), new Set()); }
  const add = (t: T, e: E, sz: number) => {
    let v: V[]; try { v = envs.map(env => evalA(e, env)); } catch { return; } const k = v.map(ser).join('|'); const S = seen.get(tkey(t))!;
    if (S.has(k)) return; S.add(k); bank.get(tkey(t))!.push({ e, v, sz });
  };
  for (const [n, t] of ctx) add(t, ['var', n], 1);
  for (const v of NUMLIT) add('num', ['lit', v === 0 ? 0 : v], 1);
  for (const s of STRLIT) add('str', ['lit', s], 1);
  add('bool', ['lit', true], 1); add('bool', ['lit', false], 1);
  for (const el of ELEMS) add({ list: el }, ['list', el], 1);
  const L1 = new Map<string, Ent[]>(); for (const t of TYPES) L1.set(tkey(t), bank.get(tkey(t))!.slice());
  const un = (t: T, a: Ent, make: (x: E) => E, res: T) => add(res, make(a.e), 2);
  for (const a of L1.get('num')!) { add('num', ['neg', a.e], 2); add('num', ['floor', a.e], 2); }
  for (const a of L1.get('str')!) add('num', ['slen', a.e], 2);
  for (const l of [LN, LS, LR]) for (const a of L1.get(tkey(l))!) add('num', ['llen', a.e], 2);
  for (const a of L1.get('bool')!) add('bool', ['not', a.e], 2);
  for (const a of L1.get(tkey(REC))!) { add('num', ['get', a.e, 'a'], 2); add('str', ['get', a.e, 'b'], 2); }
  for (const el of ELEMS) for (const a of L1.get(tkey(el))!) add({ list: el }, ['list', el, a.e], 2);
  void un;
  for (const p of OPS3) {
    const A = L1.get(tkey(p.kids[0]))!, B = L1.get(tkey(p.kids[1]))!;
    for (const a of A) for (const b of B) add(p.res, p.make([a.e, b.e]), 3);
  }
  // lget of a list variable with a leaf index and a default (size 4)
  for (const [lt, d] of [[LN, 0], [LS, '']] as [T, V][]) for (const l of L1.get(tkey(lt))!) for (const i of L1.get('num')!) add((lt as any).list, ['lget', l.e, i.e, ['lit', d]], 4);
  for (const l of L1.get(tkey(LR))!) for (const i of L1.get('num')!) add(REC, ['lget', l.e, i.e, ['rec', [['a', ['lit', 0]], ['b', ['lit', '']]]]], 6);
  if (CFG.bu) {   // BOTTOM-UP: more pieces from the leaves up (size up to ~11), same value on all wish rows = same piece (dedupe in add)
    let evals = 0; const EV = 9000;
    const ents = (t: T) => bank.get(tkey(t))!;
    for (let round = 0; round < 2 && evals < EV; round++) {
      const snap = new Map<string, Ent[]>(); for (const t of TYPES) snap.set(tkey(t), ents(t).slice().sort((a, b) => a.sz - b.sz));
      const small = (t: T) => snap.get(tkey(t))!.filter(x => x.sz <= 3), all = (t: T) => snap.get(tkey(t))!.filter(x => x.sz <= (round ? 7 : 3));
      for (const a of all('num')) if (a.sz >= 3 && evals++ < EV) { add('num', ['neg', a.e], a.sz + 1); add('num', ['floor', a.e], a.sz + 1); }
      for (const a of all('str')) if (a.sz >= 3 && evals++ < EV) add('num', ['slen', a.e], a.sz + 1);
      for (const a of all('bool')) if (a.sz >= 3 && evals++ < EV) add('bool', ['not', a.e], a.sz + 1);
      for (const p of OPS3) {
        const A = all(p.kids[0]), B = round ? small(p.kids[1]) : all(p.kids[1]); const A2 = round ? small(p.kids[0]) : A, B2 = round ? all(p.kids[1]) : B;
        for (const [AA, BB] of round ? [[A, B], [A2, B2]] : [[A, B]]) for (const a of AA) for (const b of BB) {
          if (a.sz + b.sz <= 2 || a.sz + b.sz + 1 > 11) continue; if (evals++ >= EV) break;
          add(p.res, p.make([a.e, b.e]), a.sz + b.sz + 1);
        }
      }
    }
  }
  if (CFG.lib) {   // LIBRARY: learned templates, slots filled with variables of the wish scope; pieces enter the bank at their real size
    for (const t of CFG.lib) {
      if (!bank.has(tkey(t.rt))) continue;
      const choices = t.slots.map(st => ctx.filter(([, ty]) => teq(ty, st)).map(([n]) => n).reverse());
      if (choices.some(c => !c.length)) continue;
      let combos: string[][] = [[]]; for (const ch of choices) { const nx: string[][] = []; for (const c of combos) for (const n of ch.slice(0, 4)) nx.push([...c, n]); combos = nx.slice(0, 12); }
      for (const cmb of combos) add(t.rt, instT(t.tpl, cmb), t.size);
    }
  }
  for (const t of TYPES) bank.get(tkey(t))!.sort((x, y) => x.sz - y.sz);
  if (bankCache.size > 400) bankCache.clear();
  bankCache.set(ckey, bank); return bank;
}

// ---------------- witnesses (a value meeting a condition) ----------------
function witness(en: Entry, t: T, R: R): V | undefined {
  if (en.k === 'eq') return en.v;
  if (en.k === 'any') return dflt(t);
  if (en.k === 'rec') { const o: any = {}; for (const [f, u] of (t as any).rec) o[f] = witness(en.f[f], u, R); return o; }
  const d = en.d; const nums: number[] = []; for (const m of d.match(/-?\d+(?:\.\d+)?/g) ?? []) nums.push(Number(m));
  const strs: string[] = []; for (const m of d.match(/"((?:[^"\\]|\\.)*)"/g) ?? []) { try { strs.push(JSON.parse(m)); } catch { } }
  const numC = [0, 1, -1, 0.5, 2, 3, 10, -0, NaN, Infinity, -Infinity, 1e16, ...nums.flatMap(n => [n, n - 1, n + 1, n - 0.5, n + 0.5])];
  const strC = ['', 'a', ' ', 'ab', '-', ...strs, ...strs.map(s => s + 'a'), ...strs.map(s => 'a' + s), ...nums.filter(n => n >= 0 && n < 20 && Number.isInteger(n)).map(n => 'a'.repeat(n)), ...[0, 1, 2, 3, 4, 5, 6].map(n => 'a'.repeat(n))];
  const cands = (t: T): V[] => t === 'num' ? numC : t === 'str' ? strC : t === 'bool' ? [true, false]
    : isList(t) ? (() => { const out: V[] = []; const el = cands(t.list).slice(0, 12); const ns = [...new Set([0, 1, 2, 3, 4, 5, 6, ...nums.filter(n => Number.isInteger(n) && n >= 0 && n < 8)])]; for (const n of ns) for (const e of el) { out.push(Array(n).fill(e)); for (let i = 0; i < n; i++) { const a: V[] = Array(n).fill(dflt(t.list)); a[i] = e; out.push(a); } } return out; })()
      : (() => { const out: V[] = []; for (const a of numC.slice(0, 12)) for (const b of strC.slice(0, 12)) out.push({ a, b }); return out; })();
  for (const c of cands(t)) if (en.test(c)) return c;
  for (let i = 0; i < 300; i++) { const w = randVal(t, R); if (en.test(w)) return w; }
  return undefined;
}

// ---------------- generator ----------------
type Kid = { c: number; w: Wish; path?: number[] };
type Move = { idea: string; e: E; kids: Kid[]; free: number; check: () => boolean; score: number; why?: string };
type Conc = { idx: number[]; envs: Env[]; vals: V[] };
const FEAS: { [k: string]: (t: T) => boolean } = {
  add: t => t === 'num', sub: t => t === 'num', mul: t => t === 'num', div: t => t === 'num', mod: t => t === 'num', neg: t => t === 'num', floor: t => t === 'num',
  slen: t => t === 'num', sindex: t => t === 'num', llen: t => t === 'num', lt: t => t === 'bool', le: t => t === 'bool', eq: t => t === 'bool', not: t => t === 'bool', and: t => t === 'bool', or: t => t === 'bool',
  if: _ => true, cat: t => t === 'str', slice: t => t === 'str', sat: t => t === 'str', list: t => isList(t), lcat: t => isList(t), map: t => isList(t), filter: t => isList(t),
  lget: t => t === 'num' || t === 'str' || tkey(t) === tkey(REC), fold: t => t === 'num' || t === 'str' || t === 'bool', rec: t => tkey(t) === tkey(REC), get: t => t === 'num' || t === 'str',
};
const WK = Symbol('wk');
export class Gen {
  cache = new Map<string, Out>(); vm: { w: number[]; b: number } | null = null; curK = 1; reopen = new Set<string>(); reviewK = 0; libN = 0; cnt = { libSolved: 0, bankSolved: 0 };
  VBETA = Number(process.env.VBETA ?? 0.3); VFREE = Number(process.env.VFREE ?? 0.05); VNID = 5; VPER = 3;
  checks = 0; looks = 0; maxDepth = 0; moves = 0; cant: string | null = null; deadline = 0; budget = 1500;
  tim: { [k: string]: number } = {};
  path = new Set<string>();
  memoOk = new Map<string, E>(); memoFail = new Map<string, number>();
  R = rng(12345);
  model: Model;
  fast: FastNet | null = null;
  constructor(model: Model) { this.model = model; if (process.env.SLOW !== '1') this.fast = new FastNet(model); if (CFG.value === 'learned') this.vm = JSON.parse(readFileSync(CFG.valueFile, 'utf8')); }
  fwd(w: Wish): Out { this.looks++; if (this.fast && w.envs.length) return this.fast.forward(w); if (!CFG.cache) return forward(this.model, encodeWish(w), w.envs.length); const k = this.key(w); let o = this.cache.get(k); if (!o) { if (this.cache.size > 30000) this.cache.clear(); o = forward(this.model, encodeWish(w), w.envs.length); this.cache.set(k, o); } return o; }
  // value of a sub-wish = chance it can be built. 'learned' = bigwish1's logistic model on the pooled state; 'ph' = placeholder from the size head only.
  value(w: Wish): number { const o = this.fwd(w); if (this.vm) { const f = [...Array.from(o.g!), o.size, Math.log2(Math.max(1, this.curK)), w.envs.length / 16]; let z = this.vm.b; for (let i = 0; i < f.length; i++) z += f[i] * this.vm.w[i]; return 1 / (1 + Math.exp(-z)); } return 1 / (1 + Math.max(1, Math.expm1(o.size)) / 6); }
  valScore(m: Move): number { let s = this.VFREE * m.free; for (const k of m.kids) { if (this.leaf(k.w)) continue; s += -Math.log(Math.max(1e-4, this.value(k.w))); } return s; }
  reset(budget: number, deadlineMs: number) { this.cache.clear(); this.reopen.clear(); this.reviewK = 0; this.checks = 0; this.looks = 0; this.maxDepth = 0; this.moves = 0; this.cant = null; this.memoOk.clear(); this.memoFail.clear(); this.budget = budget; this.deadline = Date.now() + deadlineMs; }
  wkc = new WeakMap<object, string>();
  key(w: Wish): string { let s = (w as any)[WK]; if (s === undefined) { s = this.key0(w); (w as any)[WK] = s; } return s; }
  key0(w: Wish): string { return w.ctx.map(([n, t]) => n + tkey(t)).join(',') + '>' + tkey(w.rt) + '|' + w.envs.map((e, q) => w.ctx.map(([n]) => serC(e[n])).join(';') + '=>' + entKey(w.entries[q])).join('/'); }
  keyOld(w: Wish): string { return w.ctx.map(([n, t]) => n + tkey(t)).join(',') + '>' + tkey(w.rt) + '|' + w.envs.map((e, q) => w.ctx.map(([n]) => ser(e[n])).join(';') + '=>' + (w.entries[q].k === 'eq' ? ser((w.entries[q] as any).v) : w.entries[q].k === 'pred' ? 'P' + (w.entries[q] as any).d : JSON.stringify(w.entries[q], (_k, v) => typeof v === 'function' ? undefined : typeof v === 'number' && !Number.isFinite(v) ? String(v) : v))).join('/'); }
  // ---- leaves ----
  leaf(w: Wish): E | null {
    const t = w.rt; const cands: E[] = [];
    for (const [n, u] of w.ctx) if (teq(u, t)) cands.push(['var', n]);
    const lits: V[] = t === 'num' ? NUMLIT : t === 'str' ? STRLIT : t === 'bool' ? [true, false] : isList(t) ? [[]] : [dflt(t)];
    const care = w.entries.filter(e => e.k === 'eq');
    if (care.length && care.every(e => same((e as any).v, (care[0] as any).v))) { const c = constExpr((care[0] as any).v, t); cands.push(c); }
    for (const v of lits) cands.push(constExpr(v, t));
    for (const c of cands) { let ok = true; for (let q = 0; q < w.envs.length && ok; q++) if (!meets(w.entries[q], evalA(c, w.envs[q]))) ok = false; if (ok) return c; }
    return null;
  }
  // ---- model ----
  predSize(w: Wish): number { return Math.max(1, Math.expm1(this.fwd(w).size)); }
  ideaProbs(w: Wish): [string, number][] {
    const o = this.fwd(w);
    const out: [string, number][] = []; let mx = -1e9;
    IDEAS.forEach((id, i) => { if (id === 'lit' || id === 'var' || id === 'let' || !FEAS[id]?.(w.rt)) return; mx = Math.max(mx, o.logits[i]); });
    let Z = 0; IDEAS.forEach((id, i) => { if (id === 'lit' || id === 'var' || id === 'let' || !FEAS[id]?.(w.rt)) return; const p = Math.exp(o.logits[i] - mx); Z += p; out.push([id, p]); });
    return out.map(([i, p]) => [i, p / Z] as [string, number]).sort((a, b) => b[1] - a[1]);
  }
  // ---- concretize: rows with a care entry get a concrete value (witness for conditions) ----
  conc(w: Wish): Conc | null {
    const idx: number[] = [], envs: Env[] = [], vals: V[] = [];
    for (let q = 0; q < w.envs.length; q++) {
      const en = w.entries[q]; if (en.k === 'any') continue;
      const v = witness(en, w.rt, this.R); if (v === undefined) return null;
      idx.push(q); envs.push(w.envs[q]); vals.push(v);
    }
    return idx.length ? { idx, envs, vals } : null;
  }
  fullKid(w: Wish, c: Conc, cw: ChildWish, cty: T, ctx2?: Ctx): Wish {   // child wish over the parent's rows (ANY on dropped rows), or over new rows for lambda children
    if (ctx2) return { ctx: ctx2, rt: cty, envs: cw.envs, entries: cw.entries };
    const entries: Entry[] = w.envs.map(() => ANY); c.idx.forEach((q, i) => entries[q] = cw.entries[i]);
    return { ctx: w.ctx, rt: cty, envs: w.envs, entries };
  }
  derive(e: E, c: number, cc: Conc): ChildWish | null { try { const cw = rule(e, c, cc.envs, cc.vals); return cw.cls === 'exact' || cw.cls === 'symbolic' ? cw : null; } catch { return null; } }
  // generic check of one derived child with real siblings (core1 composeCheck); several derived children: all witnesses together
  checkOne(e: E, c: number, cw: ChildWish, cc: Conc, cty: T): boolean { const ee = JSON.parse(JSON.stringify(e)); const d = constExpr(dflt(cty), cty); if (ee[0] === 'rec') ee[1][c - 1][1] = d; else ee[c] = d; return composeCheck(ee, c, cw, cc.envs, cc.vals, cty, this.R).ok; }
  checkJoint(tpl: E, kids: { c: number; entries: Entry[]; t: T }[], cc: Conc): boolean {
    for (let rep = 0; rep < 3; rep++) for (let q = 0; q < cc.envs.length; q++) {
      const env: Env = { ...cc.envs[q] };
      for (const k of kids) { const en = k.entries[q]; const w = en.k === 'any' ? randVal(k.t, this.R) : witness(en, k.t, this.R); if (w === undefined) return true; env['__w' + k.c] = w; }
      if (!same(evalA(tpl, env), cc.vals[q])) return false;
    }
    return true;
  }
  // ---- candidate moves for an idea ----
  cands(idea: string, w: Wish, cc: Conc): Move[] {
    const out: Move[] = []; const bank = () => buildBank(w.ctx, cc.envs);
    const bk = (t: T, maxSz = 99) => bank().get(tkey(t))!.filter(x => x.sz <= maxSz).slice(0, 150);
    const nctx = (name: string, t: T): Ctx => [...w.ctx, [name, t]];
    const one = (e: E, c: number, cty: T, free: number, ctx2?: Ctx) => {   // single derived child c, siblings real
      const cw = this.derive(e, c, cc); if (!cw) return;
      const kid = this.fullKid(w, cc, cw, cty, ctx2);
      const tpl = e;
      out.push({ idea, e: tpl, kids: [{ c, w: kid }], free, score: 0, check: () => this.checkOne(e, c, cw, cc, cty) });
    };
    const fwdAll = (e: E, free: number) => { for (let q = 0; q < w.envs.length; q++) { const en = w.entries[q]; if (en.k === 'any') continue; if (!meets(en, evalA(e, w.envs[q]))) return; } out.push({ idea, e, kids: [], free, score: 0, check: () => true }); };
    switch (idea) {
      case 'neg': one(['neg', PH], 1, 'num', 0); break;
      case 'floor': one(['floor', PH], 1, 'num', 0); break;
      case 'not': one(['not', PH], 1, 'bool', 0); break;
      case 'slen': one(['slen', PH], 1, 'str', 0); break;
      case 'llen': for (const t of [LN, LS, LR]) one(['llen', PH], 1, t, 0); break;
      case 'get': one(['get', PH, w.rt === 'num' ? 'a' : 'b'], 1, REC, 0); break;
      case 'add': case 'sub': case 'mul': case 'div': for (const c of [1, 2]) for (const s of bk('num')) one(c === 1 ? [idea, PH, s.e] : [idea, s.e, PH], c, 'num', s.sz); break;
      case 'and': case 'or': for (const c of [1, 2]) for (const s of bk('bool')) one(c === 1 ? [idea, PH, s.e] : [idea, s.e, PH], c, 'bool', s.sz); break;
      case 'lt': case 'le': case 'eq': for (const ot of (idea === 'eq' ? ['num', 'str', 'bool'] : ['num', 'str']) as T[]) for (const c of [1, 2]) for (const s of bk(ot)) one(c === 1 ? [idea, PH, s.e] : [idea, s.e, PH], c, ot, s.sz); break;
      case 'cat': case 'lcat': {
        const ct: T = idea === 'cat' ? 'str' : w.rt;
        for (const c of [1, 2]) for (const s of bk(ct)) one(c === 1 ? [idea, PH, s.e] : [idea, s.e, PH], c, ct, s.sz);
        // both parts unknown: a fixed split point (first k units / last k units), both parts derived (joint check)
        const mn = Math.min(...cc.vals.map(v => (v as any).length));
        for (const mode of ['pre', 'suf']) for (let k = 1; k <= Math.min(mn, 6); k++) {
          const e1: Entry[] = [], e2: Entry[] = [];
          for (const v of cc.vals) { const n = (v as any).length, cut = mode === 'pre' ? k : n - k; e1.push({ k: 'eq', v: (v as any).slice(0, cut) }); e2.push({ k: 'eq', v: (v as any).slice(cut) }); }
          const kids = [{ c: 1, w: this.fullKid(w, cc, { cls: 'exact', envs: cc.envs, entries: e1 }, ct) }, { c: 2, w: this.fullKid(w, cc, { cls: 'exact', envs: cc.envs, entries: e2 }, ct) }];
          out.push({ idea, e: [idea, PH, PH], kids, free: 0, score: 0, check: () => this.checkJoint([idea, ['var', '__w1'], ['var', '__w2']], [{ c: 1, entries: e1, t: ct }, { c: 2, entries: e2, t: ct }], cc) });
        }
        break;
      }
      case 'sat': for (const s of bk('num', 2)) one(['sat', PH, s.e], 1, 'str', s.sz); for (const s of bk('str', 2)) one(['sat', s.e, PH], 2, 'num', s.sz); break;
      case 'slice': for (const s of bk('str', 2)) for (const x of bk('num', 2)) { one(['slice', s.e, PH, x.e], 2, 'num', s.sz + x.sz); one(['slice', s.e, x.e, PH], 3, 'num', s.sz + x.sz); } break;
      case 'lget': {
        const lt = w.rt === 'num' ? LN : w.rt === 'str' ? LS : LR; const dflts = bk(w.rt, 2).slice(0, 12), idxs = bk('num', 2).slice(0, 20), ls = bk(lt, 2).slice(0, 12);
        for (const i of idxs) for (const d of dflts) one(['lget', PH, i.e, d.e], 1, lt, i.sz + d.sz);
        for (const l of ls) for (const d of dflts) one(['lget', l.e, PH, d.e], 2, 'num', l.sz + d.sz);
        for (const l of ls) for (const i of idxs) one(['lget', l.e, i.e, PH], 3, w.rt, l.sz + i.sz);
        break;
      }
      case 'rec': {
        const e: E = ['rec', [['a', PH], ['b', PH]]]; const cws = [1, 2].map(c => this.derive(['rec', [['a', ['lit', 0]], ['b', ['lit', '']]]], c, cc)); if (!cws[0] || !cws[1]) break;
        const tpl: E = ['rec', [['a', ['var', '__w1']], ['b', ['var', '__w2']]]]; const kids = [{ c: 1, w: this.fullKid(w, cc, cws[0], 'num') }, { c: 2, w: this.fullKid(w, cc, cws[1], 'str') }];
        out.push({ idea, e, kids, free: 0, score: 0, check: () => this.checkJoint(tpl, [{ c: 1, entries: kids[0].w.entries, t: 'num' }, { c: 2, entries: kids[1].w.entries, t: 'str' }], cc) }); break;
      }
      case 'list': {
        if (!isList(w.rt)) break; const n = (cc.vals[0] as V[]).length; if (n < 1 || n > 6 || !cc.vals.every(v => (v as V[]).length === n)) break;
        const el = w.rt.list; const e: E = ['list', el, ...Array(n).fill(PH)]; const tpl: E = ['list', el, ...Array.from({ length: n }, (_, i) => ['var', '__w' + (i + 2)])];
        const probe: E = ['list', el, ...Array.from({ length: n }, () => constExpr(dflt(el), el))]; const kids: Kid[] = []; const ks: any[] = [];
        for (let i = 0; i < n; i++) { const cw = this.derive(probe, i + 2, cc); if (!cw) return out; const kw = this.fullKid(w, cc, cw, el); kids.push({ c: i + 2, w: kw }); ks.push({ c: i + 2, entries: kw.entries, t: el }); }
        out.push({ idea, e, kids, free: 0, score: 0, check: () => this.checkJoint(tpl, ks, cc) }); break;
      }
      case 'if': {
        for (const s of bk('bool')) {
          if (s.sz === 1 && s.e[0] === 'lit') continue;
          let nt = 0, nf = 0;
          const t: Entry[] = w.envs.map(() => ANY), f: Entry[] = w.envs.map(() => ANY);
          cc.idx.forEach((q, i) => { const cv = s.v[i]; if (cv) { t[q] = w.entries[q]; nt++; } else { f[q] = w.entries[q]; nf++; } });
          if (!nt || !nf) continue;
          const kids = [{ c: 2, w: { ctx: w.ctx, rt: w.rt, envs: w.envs, entries: t } }, { c: 3, w: { ctx: w.ctx, rt: w.rt, envs: w.envs, entries: f } }];
          const tpl: E = ['if', s.e, ['var', '__w2'], ['var', '__w3']];
          out.push({ idea, e: ['if', s.e, PH, PH], kids, free: s.sz, score: 0, check: () => this.checkJoint(tpl, [{ c: 2, entries: t, t: w.rt }, { c: 3, entries: f, t: w.rt }], cc) });
        }
        break;
      }
      case 'mod': for (const a of bk('num', 2)) for (const b of bk('num', 2)) fwdAll(['mod', a.e, b.e], a.sz + b.sz); break;
      case 'sindex': for (const a of bk('str', 2)) for (const b of bk('str', 2)) fwdAll(['sindex', a.e, b.e], a.sz + b.sz); break;
      case 'map': case 'filter': {
        if (!isList(w.rt)) break;
        const e1s: T[] = idea === 'map' ? ELEMS : [w.rt.list]; const e2 = idea === 'map' ? w.rt.list : 'bool' as T;
        const nm = 'e' + w.ctx.length;
        for (const e1 of e1s) for (const l of bk({ list: e1 })) {
          if (idea === 'map' && !l.v.every((lv, i) => (lv as V[]).length === (cc.vals[i] as V[]).length)) continue;
          one([idea, l.e, nm, PH], 3, e2, l.sz, nctx(nm, e1));
        }
        break;
      }
      case 'fold': {
        for (const tr of ['num', 'str', 'bool'] as T[]) if (teq(tr, w.rt)) for (const e1 of ELEMS) {
          const lists = bk({ list: e1 }, 2), inits = bk(tr, 2); const ctx2: Ctx = [...w.ctx, ['acc' + w.ctx.length, tr], ['el' + w.ctx.length, e1]];
          const pr = rng(99); const probes: Env[] = []; for (let i = 0; i < 40; i++) { const env: Env = {}; for (const [n, t] of ctx2) env[n] = randVal(t, pr); probes.push(env); }
          const bodies = buildBank(ctx2, probes).get(tkey(tr))!;
          let tries = 0;
          for (const l of lists) for (const ini of inits) for (const b of bodies) {
            if (++tries > 6000) return out;
            const e: E = ['fold', l.e, ini.e, ctx2[ctx2.length - 2][0], ctx2[ctx2.length - 1][0], b.e];
            fwdAll(e, l.sz + ini.sz + b.sz); if (out.length >= 3) return out;
          }
        }
        break;
      }
    }
    return out;
  }
  // ---- rank the candidates of one idea (look-ahead: predicted size of the derived children) ----
  kidScore(w: Wish): number { return this.leaf(w) ? 1 : this.predSize(w); }
  rank(cs: Move[]): Move[] {
    if (CFG.value !== 'off') { cs.sort((a, b) => a.free - b.free); const sc: Move[] = []; let looked = 0; for (const m of cs) { if (looked >= 40) break; looked++; m.score = this.valScore(m); sc.push(m); } return sc.sort((a, b) => a.score - b.score); }
    if (cs.length <= 1) { cs.forEach(c => c.score = c.free); return cs; }
    cs.sort((a, b) => a.free - b.free);
    const scored: Move[] = []; let looked = 0;
    for (const m of cs) {
      if (!m.kids.length) { m.score = m.free; scored.push(m); continue; }
      const leafs = m.kids.map(k => this.leaf(k.w));
      if (leafs.every(x => x)) { m.score = m.free + m.kids.length; scored.push(m); continue; }
      if (looked >= 40) continue; looked++;
      m.score = m.free + m.kids.reduce((s, k, i) => s + (leafs[i] ? 1 : this.predSize(k.w)), 0); scored.push(m);
    }
    return scored.sort((a, b) => a.score - b.score);
  }
  movesFor(w: Wish, k: number): Move[] {
    const probs = this.ideaProbs(w); const cc = this.conc(w); if (!cc) return [];
    const lists: Move[][] = []; const out: Move[] = [];
    let tried = 0;
    if (CFG.value !== 'off') {   // value-guided: several ideas, a few ranked candidates each, merged by -beta*log P(idea) + sum -log value(kids)
      this.curK = k; const pool: { m: Move; key: number }[] = [];
      for (const [id, p] of probs) {
        if (tried >= this.VNID) break; tried++;
        let cs: Move[] = []; try { cs = this.rank(this.cands(id, w, cc).filter(m => !m.kids.some(kd => this.path.has(this.key(kd.w))))); } catch (e) { cs = []; }
        for (const m of cs.slice(0, this.VPER)) pool.push({ m, key: -this.VBETA * Math.log(Math.max(p, 1e-4)) + m.score });
      }
      if (CFG.lib) for (const m of this.rank(this.libMoves(w, cc)).slice(0, this.VPER)) pool.push({ m, key: m.score });
      pool.sort((a, b) => a.key - b.key); return pool.slice(0, Math.max(k, 1) * 2).map(x => x.m);
    }
    for (const [id] of probs) {
      if (lists.length >= Math.max(k, 1) + 1 || tried >= 10) break; tried++;
      const tt = Date.now(); let cs: Move[] = []; try { cs = this.rank(this.cands(id, w, cc).filter(m => !m.kids.some(kd => this.path.has(this.key(kd.w))))); } catch (e) { cs = []; }
      this.tim[id] = (this.tim[id] ?? 0) + Date.now() - tt;
      if (cs.length) lists.push(cs);
      if (CFG.lib && lists.length === CFG.libPos && !(lists as any).libDone) { (lists as any).libDone = true; let lm: Move[] = []; try { lm = this.rank(this.libMoves(w, cc).filter(m => !m.kids.some(kd => this.path.has(this.key(kd.w))))); } catch (e) { lm = []; } if (lm.length) lists.push(lm); }
    }
    if (CFG.lib && !(lists as any).libDone) { let lm: Move[] = []; try { lm = this.rank(this.libMoves(w, cc).filter(m => !m.kids.some(kd => this.path.has(this.key(kd.w))))); } catch (e) { lm = []; } if (lm.length) lists.push(lm); }
    for (let round = 0; out.length < k && round < 4; round++) for (const l of lists) { if (l[round] && out.length < k) out.push(l[round]); }
    return out;
  }
  bankMatch(w: Wish): E | null {
    if (!w.envs.length) return null;
    const ents = buildBank(w.ctx, w.envs).get(tkey(w.rt)) ?? [];
    for (const en of ents) { let ok = true; for (let q = 0; q < w.envs.length && ok; q++) if (!meets(w.entries[q], en.v[q])) ok = false; if (ok) return en.e; }
    return null;
  }
  // ---- solve one wish (all open wishes of a level are the children of the previous level's moves) ----
  solve(w: Wish, k: number, depth: number): E | null {
    this.maxDepth = Math.max(this.maxDepth, depth);
    const key = this.key(w); const hit = this.memoOk.get(key); if (hit) return hit;
    const l = this.leaf(w); if (l) { this.memoOk.set(key, l); return l; }
    if (process.env.BANKMATCH === '1' || CFG.bu || CFG.lib) {   // v2 / bottom-up / library: a piece from the bank that already meets the whole wish ends the branch   // v2: a small piece (bank, up to 3-4 nodes) that already meets the whole wish (also conditions) ends the branch
      const bm = this.bankMatch(w); if (bm) { this.cnt.bankSolved++; this.memoOk.set(key, bm); return bm; }
    }
    const mf = this.memoFail.get(key) ?? 0;
    if (this.reviewK) {   // REVIEW round: only the first reviewFix failed wishes met top-down are re-opened (with the bigger k); other failures stay failed
      if (mf > 0) { if (!this.reopen.has(key)) { if (this.reopen.size >= CFG.reviewFix) return null; this.reopen.add(key); } k = this.reviewK; }
      else k = Math.max(k, this.reviewK);
    } else if (mf >= k) return null;
    if (depth > 20) { this.cant ??= 'too deep'; return null; }
    if (Date.now() > this.deadline) { this.cant ??= 'out of time'; return null; }
    this.path.add(key);
    try { return this.solveMoves(w, k, depth, key); } finally { this.path.delete(key); }
  }
  solveMoves(w: Wish, k: number, depth: number, key: string): E | null {
    const mv = this.movesFor(w, k);
    if (!mv.length) { this.cant ??= 'no legal move'; this.memoFail.set(key, k); return null; }
    for (const m of mv) {
      if (this.checks >= this.budget) { this.cant ??= 'out of checks'; return null; }
      this.checks += Math.max(1, m.kids.length); this.moves++;
      if (process.env.TRACE) console.log(' '.repeat(depth * 2) + m.idea + ' ' + JSON.stringify(m.e).slice(0, 90) + ' wish rows ' + w.envs.length + ' care ' + w.entries.filter(e => e.k !== 'any').length + ' rt ' + tkey(w.rt));
      if (!m.check()) { if (process.env.TRACE) console.log(' '.repeat(depth * 2) + ' CHECK FAILED'); continue; }
      const subs: E[] = []; let ok = true;
      for (const kid of m.kids) { const s = this.solve(kid.w, k, depth + 1); if (!s) { ok = false; break; } subs.push(s); }
      if (!ok) { if (this.cant === 'out of checks' || this.cant === 'out of time') return null; continue; }
      const e: E = JSON.parse(JSON.stringify(m.e));
      m.kids.forEach((kid, i) => setPath(e, kid.path ?? [kid.c], subs[i]));
      if (m.idea.startsWith('lib')) this.cnt.libSolved++;
      this.memoOk.set(key, e); return e;
    }
    this.memoFail.set(key, k); return null;
  }
  // top: k = 1, 2, 4 (checks and time are shared)
  build(root: Wish, ks: number[], budget: number, ms: number): { e: E | null; k: number } {
    const R = CFG.reviewRounds;
    if (!R) {
      this.reset(budget, ms);
      for (const k of ks) {
        this.cant = null; const e = this.solve(root, k, 0);
        if (e) return { e, k };
        if (this.cant === 'out of checks' || this.cant === 'out of time') return { e: null, k };
      }
      return { e: null, k: ks[ks.length - 1] };
    }
    // TOP-FIRST DRAFT + REVIEW ROUNDS: the draft is k=1 with 40% of the same check/time budget; every review round re-opens the first reviewFix failed wishes
    // (met top-down) with a bigger k (2,4,8..), solved parts are kept (memoOk). Total time and checks = the same as without review.
    const t0 = Date.now(); this.reset(budget, ms); this.budget = Math.floor(budget * 0.4); this.deadline = t0 + ms * 0.4;
    this.cant = null; let e = this.solve(root, 1, 0); if (e) return { e, k: 1 };
    for (let r = 1; r <= R && !e; r++) {
      const left = R - r + 1; const chk0 = this.checks;
      this.budget = this.checks + Math.floor((budget - this.checks) / left); this.deadline = Date.now() + Math.max(0, (t0 + ms - Date.now()) / left);
      if (Date.now() >= t0 + ms) break;
      this.cant = null; this.reopen.clear(); this.reviewK = Math.min(16, 2 ** r);
      e = this.solve(root, this.reviewK, 0); if (e) return { e, k: this.reviewK };
      if (this.cant === 'no legal move' && this.checks === chk0) break;
    }
    return { e: null, k: this.reviewK || 1 };
  }
  // ---- library moves: a learned template with ONE slot left open; the child wish at the open slot is derived level by level down the template ----
  libInfo = new Map<number, { holes: { slot: number; path: number[]; types: T[] }[] }>();
  prepLib(t: Tpl) {
    let li = this.libInfo.get(t.id); if (li) return li; li = { holes: [] };
    try {
      const anns: Ann[] = []; annotate(t.tpl, t.slots.map((st, i) => ['$' + i, st] as [string, T]), [], anns);
      for (const h of t.holes) { const types: T[] = []; let ok = true; for (let j = 1; j <= h.path.length; j++) { const a = anns.find(x => x.path.length === j && x.path.every((v, q) => v === h.path[q])); if (!a) { ok = false; break; } types.push(a.t); } if (ok) li.holes.push({ slot: h.slot, path: h.path, types }); }
    } catch { }
    this.libInfo.set(t.id, li); return li;
  }
  libMoves(w: Wish, cc: Conc): Move[] {
    const out: Move[] = []; if (!CFG.lib) return out;
    for (const t of CFG.lib) {
      if (!teq(t.rt, w.rt)) continue; const li = this.prepLib(t);
      for (const h of li.holes) {
        const others = t.slots.map((_, i) => i).filter(i => i !== h.slot);
        const choices = others.map(i => w.ctx.filter(([, ty]) => teq(ty, t.slots[i])).map(([n]) => n).reverse().slice(0, 4));
        if (choices.some(c => !c.length)) continue;
        let combos: string[][] = [[]]; for (const ch of choices) { const nx: string[][] = []; for (const c of combos) for (const n of ch) nx.push([...c, n]); combos = nx.slice(0, 6); }
        for (const cmb of combos) {
          const names: string[] = new Array(t.slots.length).fill(''); others.forEach((si, j) => names[si] = cmb[j]);
          const e = instT(t.tpl, names, { slot: h.slot, ph: PH }); this.libN++;
          let curCC = cc, ok = true; const levelChecks: (() => boolean)[] = []; let lastCw: ChildWish | null = null;
          for (let j = 0; j < h.path.length && ok; j++) {
            const X = getAt(e, h.path.slice(0, j)); const c = h.path[j]; const cty = h.types[j];
            const cw = this.derive(X, c, curCC); if (!cw || cw.entries.length !== curCC.envs.length) { ok = false; break; }
            const cci = curCC; levelChecks.push(() => this.checkOne(X, c, cw, cci, cty)); lastCw = cw;
            if (j < h.path.length - 1) {
              const vals: V[] = []; for (let q = 0; q < cw.entries.length; q++) { const v = witness(cw.entries[q], cty, this.R); if (v === undefined) { ok = false; break; } vals.push(v); }
              if (!ok) break; curCC = { idx: cc.idx, envs: cw.envs, vals };
            }
          }
          if (!ok || !lastCw) continue;
          const kid = this.fullKid(w, cc, lastCw, h.types[h.types.length - 1]);
          out.push({ idea: 'lib' + t.id, e, kids: [{ c: h.path[0], path: h.path, w: kid }], free: size(e) - 2, score: 0, check: () => levelChecks.every(f => f()) });
        }
      }
    }
    return out;
  }
}
void size; void pickRows; void NROWS; void RF;
