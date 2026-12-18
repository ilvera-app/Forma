// srv.ts (M14): the REAL checker as a line-JSON server. The loop (python) never sees the hidden graph's structure.
// What this process knows: the old functions as BLACK BOXES (questions -> answers; READ of the old repo), the head model, and the concepts the LOOP made.
// Commands (one JSON per line): init, open, root, tab, try, verify, finish, stats.
import { createInterface } from 'node:readline';
import { readFileSync, appendFileSync } from 'node:fs';
import { evalA, tkey, ser, same, rng, runA, toJ } from '../../../toyworld/core1/core.ts';
import type { E, T, V, Prog } from '../../../toyworld/core1/core.ts';
import { inl as repoInl, progOf, genRepo } from '../../../toyworld/long2/repo.ts';
import { toW, check, wrapFn } from '../../../model/spec/spec.ts';
import { Model, generate, itemCtx, combosInOrder } from '../../../model/data/head.ts';
import { q1Edges } from '../../../toyworld/core1_fix/edges_q1.ts';
import { judgeFinal } from '../../../model/loop3fix/common.ts';
import { edgeQuestions2, aimedQuestions, makePool2, counterExamples2 } from './edgegen2.ts';

const MAXD = Number(process.env.MAXD ?? 6);
const NR = Number(process.env.NR ?? 80);          // rows of a root table
const NG = Number(process.env.NG ?? 80);          // rows used to GENERATE candidate columns (all rows are used to CHECK)
const GEN_MAXS = Number(process.env.GEN_MAXS ?? 4), GEN_P = Number(process.env.GEN_P ?? 60), GEN_MAXC = Number(process.env.GEN_MAXC ?? 120000);
let curS = GEN_MAXS;
const BUDGET = Number(process.env.BUDGET ?? 30000);
const HEADMODEL = process.env.HEADMODEL ?? 'C:/Users/ilver/Desktop/AI/model/data/out/model_final.json';

type Fn = { id: number; params: [string, T][]; ret: T; body: E; level: number };
type Cand = { t: string; ty: string; kids: Cand[]; col: any[]; cost: number; key: string; size: number; e?: E; s?: number };
type C = {
  id: string; fn: number; names: string[]; types: T[]; resTy: T; ins: V[][]; outs: V[]; depth: number;
  state: 'open' | 'cut' | 'leaf'; expr?: E; skel?: E; kids?: string[]; uses?: number[]; pools?: any; ctx?: any; exprs?: Map<string, Cand[]>; tried: number;
};
let M: Model; let SIG: { [s: string]: any[] } = {};
let fns: Fn[] = []; let memo = new Map<number, E>(); const concepts = new Map<string, C>(); const rootFn: number[] = [];
const stats = { tests: 0, gens: 0, cutCalls: 0, leafCalls: 0, genMs: 0, searchMs: 0, oracle: 0 };
const fileCache = new Map<string, any>();
const POOLCACHE = process.env.POOLCACHE === '1'; const PC = new Map<string, any>();
const TM: any = {}; const tadd = (k: string, ms: number) => { const o = TM[k] ??= { n: 0, ms: 0 }; o.n++; o.ms += ms; };
const seenKeys = new Map<string, number>(); const DUP: any = { retry: 0, cacheUse: 0, try: 0, tryHit: 0, pool: 0, poolHit: 0, tryMsHit: 0, poolMsHit: 0 };

// ---- types as keys
function parseT(s: string): T {
  let i = 0;
  const p = (): T => {
    if (s.startsWith('num', i)) { i += 3; return 'num'; } if (s.startsWith('str', i)) { i += 3; return 'str'; } if (s.startsWith('bool', i)) { i += 4; return 'bool'; }
    if (s.startsWith('L<', i)) { i += 2; const t = p(); i++; return { list: t }; }
    if (s.startsWith('R{', i)) { i += 2; const f: [string, T][] = []; while (s[i] !== '}') { let j = i; while (s[j] !== ':') j++; const n = s.slice(i, j); i = j + 1; f.push([n, p()]); if (s[i] === ',') i++; } i++; return { rec: f }; }
    throw new Error('type ' + s);
  };
  return p();
}
const tyIsList = (t: string) => t.startsWith('L<');
const leafTok = (t: string) => /^(IN\d|RES|PRE\d|SUF\d|N:|S:|B:|EMPTY)/.test(t);
const peelTok = (t: string) => /^(RES|PRE\d|SUF\d)/.test(t);

function remapCalls(e: any, off: number): any {
  if (!Array.isArray(e)) return e; if (e[0] === 'lit' || e[0] === 'var') return e;
  if (e[0] === 'rec') return ['rec', e[1].map(([f, x]: any) => [f, remapCalls(x, off)])];
  if (e[0] === 'call') return ['call', e[1] + off, ...e.slice(2).map((x: any) => remapCalls(x, off))];
  return e.map((x: any) => Array.isArray(x) ? remapCalls(x, off) : x);
}
const callsIn = (e: any, s: Set<number> = new Set()): Set<number> => { if (!Array.isArray(e) || e[0] === 'lit' || e[0] === 'var') return s; if (e[0] === 'rec') { for (const [, x] of e[1]) callsIn(x, s); return s; } if (e[0] === 'call') s.add(e[1]); for (const x of e) if (Array.isArray(x)) callsIn(x, s); return s; };

// ---- oracle: the old function j as a black box (READ questions)
const fnCache = new Map<number, (a: V[]) => V>();
function oracleFn(j: number): (a: V[]) => V {
  let f = fnCache.get(j); if (f) return f;
  const pr = progOf(fns, fns[j], memo); const names = pr.params.map(p => p[0]);
  const raw = (a: V[]) => { stats.oracle++; const env: any = {}; names.forEach((n, i) => env[n] = a[i]); return evalA(pr.body, env); };
  if (process.env.ORMEMO === '1') { const mm = new Map<string, any>(); f = (a: V[]) => { const k = a.map(ser).join('|'); if (mm.has(k)) { const v = mm.get(k); if (v && v.__thrown) throw new Error('memo'); return v; } let v: any; try { v = raw(a); } catch (e) { if (mm.size < 400000) mm.set(k, { __thrown: 1 }); throw e; } if (mm.size < 400000) mm.set(k, v); return v; }; }
  else f = raw;
  fnCache.set(j, f); return f;
}
const inlE = (e: E): E => repoInl(fns, e, memo);
function evalCol(e: E, c: C, rows = c.ins.length): V[] {
  const ie = inlE(e); const out: V[] = new Array(rows);
  for (let r = 0; r < rows; r++) { const env: any = {}; c.names.forEach((n, i) => env[n] = c.ins[r][i]); out[r] = evalA(ie, env); }
  return out;
}

// ---- candidate -> expression
function candE(c: Cand, cc: C): E | null {
  if (c.e) return c.e;
  const t = c.t;
  if (peelTok(t)) return null;
  if (t.startsWith('IN')) return ['var', cc.names[Number(t.slice(2))]];
  if (t.startsWith('N:')) return ['lit', toJ(Number(t.slice(2)))];
  if (t.startsWith('S:')) return ['lit', JSON.parse(t.slice(2))];
  if (t.startsWith('B:')) return ['lit', t === 'B:true'];
  if (t === 'EMPTY') return ['list', (parseT(c.ty) as any).list];
  const ks: E[] = []; for (const k of c.kids) { const x = candE(k, cc); if (!x) return null; ks.push(x); }
  if (t.startsWith('GET:')) return ['get', ks[0], t.slice(4)];
  if (t === 'LIST1' || t === 'LIST2') return ['list', (parseT(c.ty) as any).list, ...ks];
  if (/^(lt|le|eq):/.test(t)) return [t.split(':')[0], ...ks];
  return [t, ...ks];
}
function setE(c: Cand, cc: C): void { if (!c.e) { const x = candE(c, cc); if (x) c.e = x; } }

// ---- project
const fnsOf = (g: any): any[] => g.meta.fns ?? genRepo(g.meta.N, g.meta.seed).repo;
function openProject(parts: [string, number][]) {
  fns = []; memo = new Map(); fnCache.clear(); concepts.clear(); rootFn.length = 0;
  for (const [file, idx] of parts) {
    let d = fileCache.get(file); if (!d) { d = JSON.parse(readFileSync(file, 'utf8')); fileCache.set(file, d); if (fileCache.size > 3) fileCache.delete(fileCache.keys().next().value!); }
    const g = d.graphs[idx]; const off = fns.length;
    for (const f of fnsOf(g)) fns.push({ id: f.id + off, params: f.params, ret: f.ret, body: remapCalls(f.body, off), level: f.level });
  }
  return fns.map(f => ({ id: f.id, params: f.params, ret: f.ret, level: f.level }));
}

import { randVal } from '../../../toyworld/core1/core.ts';
// m16b: literals of EVERY function called (transitively) go into the loop's own questions (raw callee bodies, besides the inlined body)
function calleeBodies(j: number, body: E, from: Fn[] = fns): E[] {
  const seen = new Set<number>(); const out: E[] = []; const go = (e: E) => { for (const k of callsIn(e)) if (!seen.has(k) && from[k]) { seen.add(k); out.push(from[k].body); go(from[k].body); } }; go(body); return out;
}
function rootRows2(j: number): { rows: V[][]; outs: V[] } {
  const pr = progOf(fns, fns[j], memo); const R = rng(4000 + j * 7);
  const seen = new Set<string>(); const rows: V[][] = []; const outs: V[] = [];
  const add = (a: V[]) => { const k = a.map(ser).join('|'); if (seen.has(k)) return; let o: V; try { o = runA(pr, a); } catch { return; } seen.add(k); rows.push(a); outs.push(o); };
  const pick = <X>(arr: X[], n: number): X[] => { if (arr.length <= n) return arr; const o: X[] = []; for (let i = 0; i < n; i++) o.push(arr[Math.floor(i * arr.length / n)]); return o; };
  let q1: V[][] = []; try { q1 = q1Edges(pr); } catch { }
  let eq: V[][] = []; try { eq = edgeQuestions2(pr, [pr.body, ...calleeBodies(j, fns[j].body)], R, 2); } catch { }
  let am: V[][] = []; try { am = aimedQuestions(pr, [pr.body], R, 2); } catch { }
  for (const a of pick(q1, Math.floor(NR * 0.25))) add(a);
  for (const a of pick(eq, Math.floor(NR * 0.2))) add(a);
  for (const a of pick(am, Math.floor(NR * 0.25))) add(a);
  let guard = 0; while (rows.length < NR && guard++ < NR * 6) add(pr.params.map(([, t]) => randVal(t, R)));
  return { rows, outs };
}

const EXTRA = new Map<number, [V[], V][]>();
function makeRoot(j: number): C {
  const { rows, outs } = rootRows2(j); for (const [xa, xw] of EXTRA.get(j) ?? []) { rows.push(xa); outs.push(xw); } const f = fns[j]; if (process.env.ROT) outs.push(outs.shift()!);
  const c: C = { id: 'F' + j, fn: j, names: f.params.map(p => p[0]), types: f.params.map(p => p[1]), resTy: f.ret, ins: rows, outs, depth: 0, state: 'open', tried: 0 };
  concepts.set(c.id, c); rootFn[j] = 1; return c;
}

// ---- pools (head `generate`) + library calls + records
function typeReg(c: C): Map<string, T> {
  const reg = new Map<string, T>(); const add = (t: T) => { const k = tkey(t); if (reg.has(k)) return; reg.set(k, t); if (typeof t === 'object') { if ('list' in t) add(t.list); else t.rec.forEach(([, u]) => add(u)); } };
  ['num', 'str', 'bool'].forEach(x => add(x as T)); c.types.forEach(add); add(c.resTy); for (const f of fns) { f.params.forEach(p => add(p[1])); add(f.ret); }
  return reg;
}
function mkItem(c: C, op: string, nk: number) {
  const ty = c.resTy;
  return { gid: '', cid: c.id, set: '', split: '', op, names: c.names, types: c.types, resTy: c.resTy, ins: c.ins.slice(0, NG), outs: c.outs.slice(0, NG),
    parts: Array.from({ length: Math.max(nk, 1) }, () => ({ id: '', size: 1, ty, col: [], expr: null })), skel: null, psize: 0 } as any;
}
function dflt(t: T): V { return t === 'num' ? 0 : t === 'str' ? '' : t === 'bool' ? false : 'list' in t ? [] : Object.fromEntries(t.rec.map(([f, u]) => [f, dflt(u)])); }
function perturb(t: T, o: V): V {
  if (t === 'num') return 1234567.0625; if (t === 'str') return o + '#'; if (t === 'bool') return !o;
  if ('list' in t) return [...o, dflt(t.list)];
  const f0 = t.rec[0]; return { ...o, [f0[0]]: perturb(f0[1], o[f0[0]]) };
}
function ensurePools(c: C, op: string, nk: number) {
  if (c.pools && ((c as any).poolS ?? GEN_MAXS) >= curS) return c.pools;
  const _ck = 'C|' + c.fn + '|' + c.types.map(x => tkey(x)).join(',') + '|' + c.ins.slice(0, NG).map(a => a.map(ser).join(',')).join(';');
  if (POOLCACHE) { const h = PC.get(_ck); if (h) { DUP.cacheUse++; c.pools = h.pools; (c as any).fromCache = true; { const it0 = mkItem(c, op, nk); const cx: any = itemCtx(it0); cx.resKey = it0.outs.map(ser).join('|'); c.ctx = process.env.CTXFRESH === '0' ? { ...h.ctx, resKey: cx.resKey } : cx; } return c.pools; } }
  const t0 = Date.now(); stats.gens++; const _pk = 'P|' + c.types.map(x => tkey(x)).join(',') + '|' + c.ins.slice(0, NG).map(a => a.map(ser).join(',')).join(';'); DUP.pool++; const _hit = seenKeys.has(_pk); if (_hit) DUP.poolHit++; else seenKeys.set(_pk, 1);
  const it = mkItem(c, op, nk);
  // the RES leaf of the head would swallow every expression that equals the result (dedupe by column): hide it with a sentinel in row 0
  const realOuts = it.outs; it.outs = realOuts.map((o: V, i: number) => i === 0 ? perturb(c.resTy, o) : o);
  const _tg = Date.now(); const g = generate(M, it, { P: GEN_P, maxSize: curS, maxCombos: GEN_MAXC, peel: false }); tadd('gen_generate', Date.now() - _tg);
  it.outs = realOuts; (g.ctx as any).resKey = realOuts.map(ser).join('|');
  const pools: Map<string, Cand[]> = g.pools as any;
  const own = c.fn; const reg = typeReg(c);
  const isLeaf = (x: Cand) => /^(IN\d|N:|S:|B:|EMPTY)/.test(x.t);
  const ordered = (ty: string): Cand[] => (pools.get(ty) ?? []).filter(x => !peelTok(x.t) && x.t !== 'RES').sort((a, b) => a.cost - b.cost);
  const getArgs = (ty: string, nLeaf: number, nExpr: number): Cand[] => { const o = ordered(ty); return [...o.filter(isLeaf).slice(0, nLeaf), ...o.filter(x => !isLeaf(x)).slice(0, nExpr)]; };
  const seen = new Set<string>(); for (const [, l] of pools) for (const x of l) seen.add(x.ty + '|' + x.key);
  const nrows = it.ins.length; const addC = (a: Cand) => { const sk = a.ty + '|' + a.key; if (seen.has(sk)) return false; seen.add(sk); if (!pools.has(a.ty)) pools.set(a.ty, []); pools.get(a.ty)!.push(a); return true; };
  // 1. records (fields from leaves and a few small expressions)
  const recTys = [...reg.entries()].filter(([, t]) => typeof t === 'object' && 'rec' in t) as [string, any][];
  const recAdded: Cand[] = [];
  for (const [rk, rt] of recTys) {
    const lists = rt.rec.map(([, u]: any) => getArgs(tkey(u), 12, 3)); if (lists.some((l: Cand[]) => !l.length)) continue; let n = 0;
    const rec = (k: number, ch: Cand[]) => {
      if (n > 500) return;
      if (k === lists.length) {
        n++; const col: V[] = new Array(nrows); for (let r = 0; r < nrows; r++) { const o: any = {}; rt.rec.forEach(([f]: any, i: number) => o[f] = ch[i].col[r]); col[r] = o; }
        const es: E[] = []; for (const x of ch) { const e = candE(x, c); if (!e) return; es.push(e); }
        const cd: Cand = { t: 'REC', ty: rk, kids: ch, col, cost: 3 + ch.reduce((s, x) => s + x.cost * 0.3, 0), key: col.map(ser).join('|'), size: 1 + ch.reduce((s, x) => s + x.size, 0), e: ['rec', rt.rec.map(([f]: any, i: number) => [f, es[i]])] };
        if (addC(cd)) recAdded.push(cd); return;
      }
      for (const a of lists[k]) rec(k + 1, [...ch, a]);
    };
    rec(0, []);
  }
  // 2. one-element lists of records
  for (const r of recAdded) { const lk = 'L<' + r.ty + '>'; if (!reg.has(lk)) continue; const col = r.col.map((v: V) => [v]); addC({ t: 'LIST1', ty: lk, kids: [r], col, cost: r.cost + 1, key: col.map(ser).join('|'), size: r.size + 1, e: ['list', reg.get(r.ty) as any, r.e as any] }); }
  // 3. library calls (callee: earlier function of the same project); arguments from leaves / small expressions / records
  const tcall = Date.now(); tadd('gen_recs', tcall - _tg - 0);
  for (const f of fns) {
    if (f.id >= own || fnPart(f.id) !== fnPart(own)) continue; if (Date.now() - tcall > 2500) break;
    const rk = tkey(f.ret); const lists = f.params.map(p => getArgs(tkey(p[1]), 8, 3)); if (lists.some(l => !l.length)) continue;
    const ofn = oracleFn(f.id); let n = 0; if (process.env.DBG) console.error('callee', f.id, rk, lists.map(l => l.length));
    const rec = (k: number, ch: Cand[]) => {
      if (n > 300) return;
      if (k === lists.length) {
        n++; let col: V[]; try { col = new Array(nrows); for (let r = 0; r < nrows; r++) col[r] = ofn(ch.map(x => x.col[r])); } catch (er: any) { if (process.env.DBG) console.error('call fail', f.id, String(er).slice(0, 100)); return; }
        const es: E[] = []; for (const x of ch) { const e = candE(x, c); if (!e) return; es.push(e); }
        addC({ t: 'CALL:' + f.id, ty: rk, kids: ch, col, cost: 4 + ch.reduce((s, x) => s + x.cost * 0.3, 0), key: col.map(ser).join('|'), size: 1 + ch.reduce((s, x) => s + x.size, 0), e: ['call', f.id, ...es] });
        return;
      }
      for (const a of lists[k]) rec(k + 1, [...ch, a]);
    };
    rec(0, []);
  }
  tadd('gen_calls', Date.now() - tcall); c.pools = pools; (c as any).poolS = curS; c.ctx = g.ctx; if (POOLCACHE) PC.set(_ck, { pools, ctx: g.ctx }); stats.genMs += Date.now() - t0; if (_hit) DUP.poolMsHit += Date.now() - t0; return pools;
}
function fnPart(id: number): number { let p = 0; for (let i = 0; i < partStarts.length; i++) if (id >= partStarts[i]) p = i; return p; }
let partStarts: number[] = [0];

// ---- composing check on rows
function colsOk(tmpl: E, c: C, holeCols: V[][], free: E[], rows: number): boolean {
  const ie = inlE(tmpl); const env: any = {}; const nn = c.names.length;
  for (let r = 0; r < rows; r++) {
    const row = c.ins[r]; for (let i = 0; i < nn; i++) env[c.names[i]] = row[i]; for (let i = 0; i < holeCols.length; i++) env['__h' + i] = holeCols[i][r];
    let v: V; try { v = evalA(ie, env); } catch { return false; } if (!same(v, c.outs[r])) return false;
  }
  return true;
}
function subst(e: any, m: { [k: string]: E }): any { if (!Array.isArray(e)) return e; if (e[0] === 'var' && e[1] in m) return m[e[1]]; if (e[0] === 'lit') return e; if (e[0] === 'rec') return ['rec', e[1].map(([f, x]: any) => [f, subst(x, m)])]; return e.map((x: any) => Array.isArray(x) ? subst(x, m) : x); }

type Hyp = { argTys: string[]; build: (a: E[]) => E };
function hypsFor(op: string, c: C, reg: Map<string, T>): Hyp[] {
  const rk = tkey(c.resTy); const H: Hyp[] = []; const B = (argTys: string[], build: (a: E[]) => E) => H.push({ argTys, build });
  const simple = (tys: string[]) => B(tys, a => [op, ...a]);
  switch (op) {
    case 'add': case 'sub': case 'mul': case 'div': case 'mod': if (rk === 'num') simple(['num', 'num']); break;
    case 'neg': case 'floor': if (rk === 'num') simple(['num']); break;
    case 'lt': case 'le': if (rk === 'bool') { simple(['num', 'num']); simple(['str', 'str']); } break;
    case 'eq': if (rk === 'bool') { simple(['num', 'num']); simple(['str', 'str']); simple(['bool', 'bool']); } break;
    case 'not': if (rk === 'bool') simple(['bool']); break;
    case 'and': case 'or': if (rk === 'bool') simple(['bool', 'bool']); break;
    case 'if': simple(['bool', rk, rk]); break;
    case 'cat': if (rk === 'str') simple(['str', 'str']); break;
    case 'slen': if (rk === 'num') simple(['str']); break;
    case 'slice': if (rk === 'str') simple(['str', 'num', 'num']); break;
    case 'sindex': if (rk === 'num') simple(['str', 'str']); break;
    case 'sat': if (rk === 'str') simple(['str', 'num']); break;
    case 'llen': if (rk === 'num') for (const [k] of reg) if (tyIsList(k)) simple([k]); break;
    case 'lget': for (const [k, t] of reg) if (tyIsList(k) && tkey((t as any).list) === rk) simple([k, 'num', rk]); break;
    case 'lcat': if (tyIsList(rk)) simple([rk, rk]); break;
    case 'list': if (tyIsList(rk)) { const el = tkey((c.resTy as any).list); for (let n = 1; n <= 3; n++) B(Array(n).fill(el), a => ['list', (c.resTy as any).list, ...a]); } break;
    case 'rec': if (typeof c.resTy === 'object' && 'rec' in c.resTy) { const f = c.resTy.rec; B(f.map(([, u]) => tkey(u)), a => ['rec', f.map(([n], i) => [n, a[i]])]); } break;
    case 'get': for (const [k, t] of reg) if (typeof t === 'object' && 'rec' in t) for (const [fname, ft] of t.rec) if (tkey(ft) === rk) B([k], a => ['get', a[0], fname]); break;
    case 'call': for (const f of fns) if (f.id < c.fn && fnPart(f.id) === fnPart(c.fn) && tkey(f.ret) === rk) B(f.params.map(p => tkey(p[1])), a => ['call', f.id, ...a]); break;
  }
  return H;
}
function* masks(n: number, k: number): Generator<number[]> { const idx: number[] = []; const rec = function* (s: number): Generator<number[]> { if (idx.length === k) { yield idx.slice(); return; } for (let i = s; i < n; i++) { idx.push(i); yield* rec(i + 1); idx.pop(); } }; yield* rec(0); }

const costOfHole = (c: C, it: any, cd: Cand, op: string, j: number, nk: number) => {
  if (cd.e && (cd.t.startsWith('CALL') || cd.t === 'REC')) return cd.cost;
  return cd.cost + M.costOf(it, c.ctx, cd.t, 'SLOT:' + op, j * 10 + nk, cd.ty, { idx: j, n: nk });
};

type CutRes = { ok: boolean; why?: string; kids?: { cid: string; ty: T }[]; uses?: number[]; tests?: number; ms?: number };
function tryCut(c: C, op: string, nk: number): CutRes {
  const t0 = Date.now(); stats.cutCalls++;
  const reg = typeReg(c); const hyps = hypsFor(op, c, reg);
  if (!hyps.length) return { ok: false, why: 'op not supported by the checker (or type mismatch)' };
  const pools = ensurePools(c, op, nk); const it = mkItem(c, op, nk); const rk = tkey(c.resTy); const resKey = it.outs.map(ser).join('|');
  const eqCol = (a: V[], b: V[]) => { for (let r = 0; r < a.length; r++) if (!same(a[r], b[r])) return false; return true; };
  const nrowsG = it.outs.length;
  const needFilter = (h: Hyp, hm: number[], p: number): ((col: V[]) => boolean) | null => {
    const out = it.outs; const n = h.argTys.length;
    if (op === 'list') { if (!out.every((o: V) => Array.isArray(o) && o.length === n)) return () => false; return (col) => { for (let r = 0; r < nrowsG; r++) if (!same(col[r], out[r][p])) return false; return true; }; }
    if (op === 'rec') { const f = (c.resTy as any).rec[p][0]; return (col) => { for (let r = 0; r < nrowsG; r++) if (!same(col[r], out[r][f])) return false; return true; }; }
    if (op === 'lcat') return p === 0 ? (col) => { for (let r = 0; r < nrowsG; r++) { const a = col[r], o = out[r]; if (a.length > o.length) return false; for (let k = 0; k < a.length; k++) if (!same(a[k], o[k])) return false; } return true; }
      : (col) => { for (let r = 0; r < nrowsG; r++) { const a = col[r], o = out[r]; if (a.length > o.length) return false; const d = o.length - a.length; for (let k = 0; k < a.length; k++) if (!same(a[k], o[d + k])) return false; } return true; };
    if (op === 'cat') return p === 0 ? (col) => { for (let r = 0; r < nrowsG; r++) if (!out[r].startsWith(col[r])) return false; return true; } : (col) => { for (let r = 0; r < nrowsG; r++) if (!out[r].endsWith(col[r])) return false; return true; };
    if (op === 'and') return (col) => { for (let r = 0; r < nrowsG; r++) if (out[r] === true && col[r] !== true) return false; return true; };
    if (op === 'or') return (col) => { for (let r = 0; r < nrowsG; r++) if (out[r] === false && col[r] !== false) return false; return true; };
    if (op === 'not') return (col) => { for (let r = 0; r < nrowsG; r++) if (col[r] !== !out[r]) return false; return true; };
    if (op === 'neg') return (col) => { for (let r = 0; r < nrowsG; r++) if (!same(-col[r], out[r])) return false; return true; };
    return null;
  };
  void eqCol;
  let curFilter: ((col: V[]) => boolean) | null = null;
  const holeList = (ty: string, j: number): Cand[] => {
    const l = (pools.get(ty) ?? []).filter((x: Cand) => !/^(N:|S:|B:)/.test(x.t) && !peelTok(x.t) && (!curFilter || curFilter(x.col)));
    const isConst = (x: Cand) => x.t !== 'EMPTY' && x.col.length > 1 && x.col.every((v: V) => same(v, x.col[0]));
    const sc = l.map((x: Cand) => ({ x, s: costOfHole(c, it, x, op, j, nk) + (x.ty === rk && x.key === resKey ? 4 : 0) + (isConst(x) ? 6 : 0) })); sc.sort((a: any, b: any) => a.s - b.s);
    const out: Cand[] = [], seen = new Set<string>(); for (const { x, s } of sc) { if (seen.has(x.key)) continue; seen.add(x.key); out.push({ ...x, s }); if (out.length >= KH) break; } return out;
  };
  const freeList = (ty: string): Cand[] => (pools.get(ty) ?? []).filter((x: Cand) => (/^(IN\d|N:|S:|B:|EMPTY)/.test(x.t))).slice(0, 16).map((x: Cand) => ({ ...x }));
  const KH = nk === 1 ? 300 : nk === 2 ? 120 : 40; let tests = 0; const deadline = t0 + 5000;
  for (const h of hyps) {
    const n = h.argTys.length; if (nk > n) continue;
    for (const hm of masks(n, nk)) {
      const hole = new Set(hm); const freePos = [...Array(n).keys()].filter(i => !hole.has(i));
      const hl = hm.map((p, j) => { curFilter = needFilter(h, hm, p); return holeList(h.argTys[p], j); }); curFilter = null; if (hl.some(l => !l.length)) continue;
      const fl = freePos.map(p => freeList(h.argTys[p])); if (fl.some(l => !l.length)) continue;
      // free-arg combinations (small), holes in best-first order
      const fcombos: Cand[][] = []; const fr = (k: number, cur: Cand[]) => { if (fcombos.length > 150) return; if (k === fl.length) { fcombos.push(cur); return; } for (const x of fl[k]) fr(k + 1, [...cur, x]); }; fr(0, []);
      for (const fc of fcombos) {
        // template: holes -> __h<j>, free -> expression of the candidate
        const args: E[] = new Array(n); let bad = false;
        hm.forEach((p, j) => args[p] = ['var', '__h' + j]); freePos.forEach((p, k) => { const e = candE(fc[k], c); if (!e) bad = true; else args[p] = e; }); if (bad) continue;
        const tmpl = h.build(args);
        if (hm.length === 0) continue;
        for (const ix of combosInOrder(hl as any, (x: any) => x.s ?? 0)) {
          if (tests >= BUDGET || Date.now() > deadline) { stats.tests += tests; return { ok: false, why: 'budget', tests, ms: Date.now() - t0 }; }
          tests++; const cols = ix.map((i, j) => hl[j][i].col);
          if (!colsOk(tmpl, c, cols, [], Math.min(NG, c.outs.length))) continue;
          // all rows: children columns on ALL rows (recomputed from the candidates' expressions), then compose on all rows
          const kidEs: E[] = []; let okE = true; for (let j = 0; j < hm.length; j++) { const e = candE(hl[j][ix[j]], c); if (!e) { okE = false; break; } kidEs.push(e); } if (!okE) continue;
          let full: V[][]; try { full = kidEs.map(e => evalCol(e, c)); } catch { continue; }
          if (!colsOk(tmpl, c, full, [], c.outs.length)) continue;
          // accepted: children concepts (tables only; the candidates' expressions are dropped)
          const kids: { cid: string; ty: T }[] = []; const kidIds: string[] = [];
          hm.forEach((p, j) => {
            const ty = parseT(h.argTys[p]); const cid = c.id + '.' + (c.kids?.length ?? 0) + '_' + j; kidIds.push(cid);
            const kc: C = { id: cid, fn: c.fn, names: c.names, types: c.types, resTy: ty, ins: c.ins, outs: full[j], depth: c.depth + 1, state: 'open', tried: 0 };
            concepts.set(cid, kc); kids.push({ cid, ty });
          });
          const sk = subst(tmpl, Object.fromEntries(kidIds.map((id, j) => ['__h' + j, ['hole', id]])));
          clog({ k: 'cut_pool', cid: c.id, op, nk, tab: tableOf(c), tmpl, kids: kids.map((k, j) => ({ cid: k.cid, ty: k.ty, expr: kidEs[j], tab: tableOf(concepts.get(k.cid)!) })) });
          c.state = 'cut'; c.skel = sk; c.kids = kidIds; c.uses = [...callsIn(sk)]; c.pools = null; c.ctx = null;
          stats.tests += tests; return { ok: true, kids, uses: c.uses, tests, ms: Date.now() - t0 };
        }
      }
    }
  }
  stats.tests += tests; return { ok: false, why: 'no composing children found', tests, ms: Date.now() - t0 };
}

const CALLROWS = new Map<number, any>();
const CUTLOG = process.env.CUTLOG ?? '';
function clog(o: any) { if (CUTLOG) { try { appendFileSync(CUTLOG, JSON.stringify(o) + '\n'); } catch {} } }
function tableOf(c: C, n = 40) { return { names: c.names, types: c.types, ty: c.resTy, cases: c.ins.slice(0, n).map((a, i) => ({ in: a.map(toW), out: toW(c.outs[i]) })), rows: c.ins.length }; }
// ---- E117: pool-free cut by INVERSION: the checker computes the child tables from the parent table (op inverse), free args = inputs / few constants
function invCol(op: string, p: number, n: number, fv: (q: number, r: number) => V, out: V[], resTy: any): V[] | null {
  const R = out.length; const col: V[] = new Array(R);
  for (let r = 0; r < R; r++) {
    const o: any = out[r]; let v: any;
    switch (op) {
      case 'add': v = o - (fv(1 - p, r) as any); break;
      case 'sub': v = p === 0 ? o + (fv(1, r) as any) : (fv(0, r) as any) - o; break;
      case 'mul': { const f: any = fv(1 - p, r); if (!f || !Number.isInteger(o / f)) return null; v = o / f; break; }
      case 'neg': v = -o; break;
      case 'not': v = !o; break;
      case 'cat': { const f: any = fv(1 - p, r); if (typeof o !== 'string' || typeof f !== 'string') return null; if (p === 0) { if (!o.endsWith(f)) return null; v = o.slice(0, o.length - f.length); } else { if (!o.startsWith(f)) return null; v = o.slice(f.length); } break; }
      case 'lcat': { const f: any = fv(1 - p, r); if (!Array.isArray(o) || !Array.isArray(f) || f.length > o.length) return null; const d = o.length - f.length; if (p === 0) { for (let k = 0; k < f.length; k++) if (!same(f[k], o[d + k])) return null; v = o.slice(0, d); } else { for (let k = 0; k < f.length; k++) if (!same(f[k], o[k])) return null; v = o.slice(f.length); } break; }
      case 'list': if (!Array.isArray(o) || o.length !== n) return null; v = o[p]; break;
      case 'rec': v = o[resTy.rec[p][0]]; break;
      default: return null;
    }
    if (v === 0) v = 0; col[r] = v;
  }
  return col;
}

// ---- E124: CALL cut by inversion: child (hole) value per row = a generator value v with f(free.., v, ..) == parent out; generators built from the inputs, greedy cover
function callInvCol(fid: number, p: number, n: number, fv: (q: number, r: number) => V, c: C, hty: string): V[] | null {
  let fn: (a: V[]) => V; try { fn = oracleFn(fid); } catch { return null; }
  const nr = c.outs.length; const gens: V[][] = [];
  const addG = (f: (r: number) => V) => { try { const col: V[] = []; for (let r = 0; r < nr; r++) col.push(f(r)); gens.push(col); } catch {} };
  const ink = c.types.map((t, k) => ({ k, ty: tkey(t) }));
  if (hty === 'num') {
    for (let v = 0; v <= 8; v++) addG(() => v);
    for (const { k, ty } of ink) { if (ty === 'num') { addG(r => c.ins[r][k]); addG(r => (c.ins[r][k] as any) + 1); addG(r => (c.ins[r][k] as any) - 1); } if (ty === 'str') { addG(r => (c.ins[r][k] as any).length); addG(r => (c.ins[r][k] as any).length - 1); addG(r => (c.ins[r][k] as any).length + 1); } if (tyIsList(ty)) { addG(r => (c.ins[r][k] as any).length); addG(r => (c.ins[r][k] as any).length - 1); addG(r => (c.ins[r][k] as any).length + 1); addG(r => (c.ins[r][k] as any).length * 2); } }
    addG(() => -1);
  } else if (hty === 'str') {
    addG(() => ''); for (const { k, ty } of ink) if (ty === 'str') addG(r => c.ins[r][k]); for (const l of [' ', ',', '-', 'a']) addG(() => l);
  } else if (tyIsList(hty)) {
    const el = tkey((parseT(hty) as any).list); addG(() => []);
    for (const { k, ty } of ink) { if (ty === hty) { addG(r => c.ins[r][k]); addG(r => (c.ins[r][k] as any).slice(1)); } if (ty === el) addG(r => [c.ins[r][k]]); }
  } else return null;
  const col: (V | undefined)[] = new Array(nr).fill(undefined); const sol: boolean[][] = [];
  const argsAt = (r: number, v: V) => { const a: V[] = []; for (let q = 0; q < n; q++) a.push(q === p ? v : fv(q, r)); return a; };
  for (const g of gens) { const ok: boolean[] = []; for (let r = 0; r < nr; r++) { let o = false; try { o = same(fn(argsAt(r, g[r])), c.outs[r]); } catch {} ok.push(o); } sol.push(ok); }
  for (let r = 0; r < nr; r++) if (!sol.some(ok => ok[r])) return null;
  // greedy cover
  for (let it = 0; it < gens.length; it++) {
    let best = -1, bc = 0; for (let g = 0; g < gens.length; g++) { let cnt = 0; for (let r = 0; r < nr; r++) if (col[r] === undefined && sol[g][r]) cnt++; if (cnt > bc) { bc = cnt; best = g; } }
    if (best < 0) break; if (process.env.CALLCLEAN === '1' && bc < nr) return null; for (let r = 0; r < nr; r++) if (col[r] === undefined && sol[best][r]) col[r] = gens[best][r];
  }
  if (col.some(x => x === undefined)) return null; return col as V[];
}
const INV_OPS = new Set((process.env.INVOPS ?? (process.env.CALLCUT === '1' ? 'add,sub,mul,neg,not,cat,lcat,list,rec,call' : 'add,sub,mul,neg,not,cat,lcat,list,rec')).split(','));

// ---- E121: IF cut learned-free: pick the split condition from the TABLE (no pool): candidate comparisons, scored by how well each branch is explained by a constant / an input column
function tryIfCut(c: C): CutRes {
  const t0 = Date.now(); const nr = c.outs.length; console.error('IFCUT try', c.id, nr); if (nr < 8 || c.depth >= MAXD) return { ok: false, why: 'if: small' };
  const cands: E[] = []; const atoms: E[] = []; const strs: E[] = [];
  c.types.forEach((t, k) => { const v: E = ['var', c.names[k]]; const tk_ = tkey(t);
    if (tk_ === 'bool') { cands.push(v); cands.push(['not', v]); } else if (tk_ === 'num') atoms.push(v); else if (tk_ === 'str') { atoms.push(['slen', v]); strs.push(v); } else if (tk_.startsWith('L<')) atoms.push(['llen', v]); });
  const lits = [0, 1, 2, 3, -1, 10];
  for (const a of atoms) {
    let col: any[] = []; try { col = evalCol(a, c); } catch { continue; }
    const vals = [...new Set([...lits, ...[0.25, 0.5, 0.75].map(q => { const s = [...col].filter(x => typeof x === 'number' && isFinite(x)).sort((x, y) => x - y); return s.length ? s[Math.floor(q * (s.length - 1))] : 0; })])];
    for (const v of vals) { const l: E = ['lit', v]; cands.push(['lt', a, l]); cands.push(['le', a, l]); cands.push(['eq', a, l]); }
  }
  for (let i = 0; i < atoms.length; i++) for (let j = 0; j < atoms.length; j++) if (i !== j) { cands.push(['lt', atoms[i], atoms[j]]); if (i < j) cands.push(['eq', atoms[i], atoms[j]]); }
  for (const sv of strs) { for (const s of ['', ' ', 'a', '-', ',']) { cands.push(['eq', sv, ['lit', s]]); } }
  for (let i = 0; i < strs.length; i++) for (let j = i + 1; j < strs.length; j++) { cands.push(['eq', strs[i], strs[j]]); cands.push(['lt', strs[i], strs[j]]); }
  const outKey = tkey(c.resTy); const srcCols: V[][] = []; c.types.forEach((t, k) => { if (tkey(t) === outKey) srcCols.push(c.ins.map(a => a[k])); });
  const expl = (idx: number[]) => { if (!idx.length) return 0; const cnt = new Map<string, number>(); let best = 0; for (const i of idx) { const k = ser(c.outs[i]); const n = (cnt.get(k) ?? 0) + 1; cnt.set(k, n); if (n > best) best = n; }
    for (const sc of srcCols) { let n = 0; for (const i of idx) if (same(sc[i], c.outs[i])) n++; if (n > best) best = n; } return best / idx.length; };
  const B0 = expl([...Array(nr).keys()]); let bestS = -1, bestE: E | null = null, bestCol: boolean[] = [];
  const seen = new Set<string>();
  for (const e of cands) {
    let col: any[]; try { col = evalCol(e, c); } catch { continue; } if (col.some(x => typeof x !== 'boolean')) continue;
    const key = col.join(''); if (seen.has(key)) continue; seen.add(key);
    const T: number[] = [], F: number[] = []; col.forEach((x, i) => (x ? T : F).push(i));
    if (Math.min(T.length, F.length) < Math.max(3, Math.floor(nr * 0.1))) continue;
    const S = (T.length * expl(T) + F.length * expl(F)) / nr - 0.01 * JSON.stringify(e).length / 20;
    if (S > bestS) { bestS = S; bestE = e; bestCol = col; }
  }
  console.error('IFCUT best', bestS, B0, bestE ? JSON.stringify(bestE) : null); if (!bestE || bestS < B0 + 0.12) return { ok: false, why: 'if: no condition', ms: Date.now() - t0 };
  const T: number[] = [], F: number[] = []; bestCol.forEach((x, i) => (x ? T : F).push(i));
  const mk = (suffix: number, ty: T, idx: number[], outs: V[]) => { const cid = c.id + '.' + (c.kids?.length ?? 0) + '_' + suffix; const kc: C = { id: cid, fn: c.fn, names: c.names, types: c.types, resTy: ty, ins: idx.map(i => c.ins[i]), outs, depth: c.depth + 1, state: 'open', tried: 0 }; concepts.set(cid, kc); return cid; };
  const all = [...Array(nr).keys()];
  const k0 = mk(0, 'bool' as any, all, bestCol as any), k1 = mk(1, c.resTy, T, T.map(i => c.outs[i])), k2 = mk(2, c.resTy, F, F.map(i => c.outs[i]));
  const sk: E = ['if', ['hole', k0], ['hole', k1], ['hole', k2]] as any;
  c.state = 'cut'; c.skel = sk; c.kids = [k0, k1, k2]; c.uses = []; c.pools = null; c.ctx = null;
  return { ok: true, kids: [{ cid: k0, ty: 'bool' as any }, { cid: k1, ty: c.resTy }, { cid: k2, ty: c.resTy }], uses: [], tests: 0, ms: Date.now() - t0, src: 'ifcut', cond: JSON.stringify(bestE) } as any;
}

// ---- E123: LCAT split cut without pool: out = A ++ B, split point chosen from the table (prior from the pool log: 74% of true interior splits are "all but the last element")
function tryLcatSplit(c: C): CutRes {
  const t0 = Date.now(); const outs = c.outs as any[]; const nr = outs.length;
  if (c.depth >= MAXD || !nr || !outs.every(o => Array.isArray(o))) return { ok: false, why: 'lcat: not list' };
  const minL = Math.min(...outs.map(o => o.length)); const maxL = Math.max(...outs.map(o => o.length)); if (maxL < 2) return { ok: false, why: 'lcat: short' };
  const cands: { front: boolean; k: number }[] = [];
  const mode = process.env.LCATMODE ?? 'back1';
  if (minL >= 1) cands.push({ front: false, k: 1 });
  if (mode === 'all') { for (let k = 2; k < minL; k++) cands.push({ front: false, k }); for (let k = 1; k < minL; k++) cands.push({ front: true, k }); }
  const resKey = outs.map(ser).join('|'); const anc = new Set<string>([resKey]); const parts = c.id.split('.'); for (let k = 1; k < parts.length; k++) { const a2 = concepts.get(parts.slice(0, k).join('.')); if (a2) anc.add(a2.outs.map(ser).join('|')); }
  const tmpl: E = ['lcat', ['var', '__h0'], ['var', '__h1']] as any; const lty = c.resTy;
  for (const cd of cands) {
    const c0: V[] = outs.map(o => cd.front ? o.slice(0, cd.k) : o.slice(0, o.length - cd.k)); const c1: V[] = outs.map(o => cd.front ? o.slice(cd.k) : o.slice(o.length - cd.k));
    if (anc.has(c0.map(ser).join('|')) || anc.has(c1.map(ser).join('|'))) continue;
    const full = [c0, c1]; if (!colsOk(tmpl, c, full, [], nr)) continue;
    const kids: { cid: string; ty: T }[] = []; const kidIds: string[] = [];
    full.forEach((col, j) => { const cid = c.id + '.' + (c.kids?.length ?? 0) + '_' + j; kidIds.push(cid);
      const kc: C = { id: cid, fn: c.fn, names: c.names, types: c.types, resTy: lty, ins: c.ins, outs: col, depth: c.depth + 1, state: 'open', tried: 0 }; concepts.set(cid, kc); kids.push({ cid, ty: lty }); });
    const sk = subst(tmpl, Object.fromEntries(kidIds.map((id, j) => ['__h' + j, ['hole', id]])));
    c.state = 'cut'; c.skel = sk; c.kids = kidIds; c.uses = [...callsIn(sk)]; c.pools = null; c.ctx = null;
    return { ok: true, kids, uses: c.uses, tests: 0, ms: Date.now() - t0, src: 'lsplit' } as any;
  }
  return { ok: false, why: 'lcat: no split', ms: Date.now() - t0 };
}

// ---- E127: SPECIAL-CASE (edge) split: out = if EDGE then const else child(regular rows)
function tryEdgeCut(c: C, lateEA = false): CutRes {
  const t0 = Date.now(); const nr = c.outs.length; if (nr < 6 || c.depth >= MAXD) return { ok: false, why: 'edge: small' };
  const cands: E[] = [];
  c.types.forEach((t, k) => { const v: E = ['var', c.names[k]]; const tk_ = tkey(t);
    if (tk_ === 'bool') { cands.push(v); cands.push(['not', v]); }
    else if (tk_ === 'num') { for (const L of [0, 1]) { cands.push(['eq', v, ['lit', L]]); } cands.push(['lt', v, ['lit', 0]]); cands.push(['le', v, ['lit', 0]]); cands.push(['lt', ['lit', 0], v]); cands.push(['not', ['eq', v, v]]); cands.push(['lt', v, ['lit', 1]]); cands.push(['lt', ['lit', 1], v]); if (process.env.SGN0 === '1') cands.push(['lt', ['div', ['lit', 1], v], ['lit', 0]]); }
    else if (tk_ === 'str') { for (const L of [0, 1]) cands.push(['eq', ['slen', v], ['lit', L]]); cands.push(['lt', ['slen', v], ['lit', 2]]); cands.push(['lt', ['lit', 1], ['slen', v]]); cands.push(['eq', v, ['lit', '']]); }
    else if (tk_.startsWith('L<')) { for (const L of [0, 1]) cands.push(['eq', ['llen', v], ['lit', L]]); cands.push(['lt', ['llen', v], ['lit', 2]]); cands.push(['lt', ['llen', v], ['lit', 3]]); }
  });
  const resKey = c.outs.map(ser).join('|'); const anc = new Set<string>([resKey]); const parts = c.id.split('.'); for (let k = 1; k < parts.length; k++) { const a2 = concepts.get(parts.slice(0, k).join('.')); if (a2) anc.add(a2.outs.map(ser).join('|')); }
  const minT = Number(process.env.EDGEMINT ?? 1); let best: { e: E; T: number[]; F: number[]; thenConst: boolean; affE?: E | null } | null = null; const seen = new Set<string>();
  for (const e of cands) {
    let col: any[]; try { col = evalCol(e, c); } catch { continue; } if (col.some(x => typeof x !== 'boolean')) continue;
    const key = col.join(''); if (seen.has(key)) continue; seen.add(key);
    const T: number[] = [], F: number[] = []; col.forEach((x, i) => (x ? T : F).push(i));
    if (T.length < minT || F.length < 4) continue;
    const constSide = (I: number[]) => I.length > 0 && I.every(i => ser(c.outs[i]) === ser(c.outs[I[0]]));
    const EA = process.env.EDGEAFF === '1' || lateEA;
    const tryS = (Cs: number[], Rs: number[], cond: E, thenIsConst: boolean) => {
      if (Cs.length < minT || Rs.length < 4) return; let affE: E | null = null; if (!constSide(Cs)) { if (!EA || Cs.length < 4) return; affE = affExprOn(c, Cs); if (!affE) return; } const Ro = Rs.map(i => c.outs[i]);
      if (Ro.every(o => ser(o) === ser(Ro[0]))) return; if (anc.has(Ro.map(ser).join('|'))) return;
      if (!best || Cs.length > best.T.length) best = { e: cond, T: Cs, F: Rs, thenConst: thenIsConst, affE };
    };
    tryS(T, F, e, true);
    if (process.env.EDGEBOTH !== '0') tryS(F, T, e, false);
  }
  if (!best) return { ok: false, why: 'edge: none', ms: Date.now() - t0 };
  const { e, T, F, thenConst, affE: affB } = best as any; const lty = c.resTy; const tk0 = tkey(lty); const v0: any = c.outs[T[0]];
  let thenE: E | null = null; try { if (tk0 === 'num') thenE = ['lit', toJ(v0)] as any; else if (tk0 === 'str' || tk0 === 'bool') thenE = ['lit', v0] as any; } catch {}
  const kids: { cid: string; ty: T }[] = []; const kidIds: string[] = [];
  const mkc = (j: number, idx: number[]) => { const cid = c.id + '.' + (c.kids?.length ?? 0) + '_' + j; const kc: C = { id: cid, fn: c.fn, names: c.names, types: c.types, resTy: lty, ins: idx.map(i => c.ins[i]), outs: idx.map(i => c.outs[i]), depth: c.depth + 1, state: 'open', tried: 0 }; concepts.set(cid, kc); kids.push({ cid, ty: lty }); kidIds.push(cid); return cid; };
  let thenH: E; if (affB) thenH = affB; else if (thenE) thenH = thenE; else thenH = ['hole', mkc(0, T)] as any;
  const kF = mkc(1, F);
  const sk: E = (thenConst ? ['if', e, thenH, ['hole', kF]] : ['if', e, ['hole', kF], thenH]) as any;
  c.state = 'cut'; c.skel = sk; c.kids = kidIds; c.uses = [...callsIn(sk)]; c.pools = null; c.ctx = null;
  return { ok: true, kids, uses: c.uses, tests: 0, ms: Date.now() - t0, src: 'edgecut', cond: JSON.stringify(e), nT: T.length } as any;
}
function affExprOn(c: C, idx: number[]): E | null {
  const cc: any = { ...c, ins: idx.map(i => c.ins[i]), outs: idx.map(i => c.outs[i]), state: 'open', pools: null, ctx: null };
  const r: any = tryAffineLeaf(cc); return r.ok ? cc.expr : null;
}
function tryAffineLeaf(c: C): CutRes {
  const t0 = Date.now(); if (tkey(c.resTy) !== 'num' || c.outs.length < 4) return { ok: false, why: 'aff: type' };
  const atoms: E[] = []; c.types.forEach((t, k) => { const v: E = ['var', c.names[k]]; const tk_ = tkey(t); if (tk_ === 'num') atoms.push(v); else if (tk_ === 'str') atoms.push(['slen', v]); else if (tk_.startsWith('L<')) atoms.push(['llen', v]); });
  const ys = c.outs as number[]; if (!ys.every(y => typeof y === 'number')) return { ok: false, why: 'aff: nonnum' };
  const clean = (v: number): number[] => { const o = new Set<number>([v]); for (const d of [6, 9, 12, 14]) { const r = Number(v.toPrecision(d)); o.add(r); } return [...o]; };
  for (const a of atoms) {
    let xs: number[]; try { xs = evalCol(a, c) as number[]; } catch { continue; } if (!xs.every(x => typeof x === 'number')) continue;
    const ok: number[] = []; xs.forEach((x, i) => { if (Number.isFinite(x) && Number.isFinite(ys[i]) && Math.abs(x) < 1e100 && Math.abs(ys[i]) < 1e100 && Math.abs(x) > 1e-100) ok.push(i); });
    if (ok.length < 3) continue; let i1 = ok[0], i2 = -1; for (const i of ok) if (xs[i] !== xs[i1]) { i2 = i; break; } if (i2 < 0) continue;
    const A = (ys[i2] - ys[i1]) / (xs[i2] - xs[i1]); if (!Number.isFinite(A)) continue;
    const forms: E[] = [];
    for (const aa of clean(A)) { const B0 = ys[i1] - aa * xs[i1]; for (const bb of [0, ...clean(B0)]) {
      const m: E = aa === 1 ? a : aa === -1 ? ['neg', a] as any : ['mul', a, ['lit', toJ(aa)]] as any; forms.push(bb === 0 ? m : ['add', m, ['lit', toJ(bb)]] as any);
      if (aa !== 0 && Number.isFinite(1 / aa)) { const k = 1 / aa; for (const kk of clean(k)) { const dv: E = ['div', a, ['lit', toJ(kk)]] as any; forms.push(bb === 0 ? dv : ['add', dv, ['lit', toJ(bb)]] as any); } } } }
    for (const e of forms) { let col: V[]; try { col = evalCol(e, c); } catch { continue; } let good = true; for (let r = 0; r < ys.length; r++) if (!same(col[r], c.outs[r])) { good = false; break; } if (!good) continue;
      c.state = 'leaf'; c.expr = e; c.uses = [...callsIn(e)]; c.pools = null; c.ctx = null; return { ok: true, kids: [], uses: c.uses, ms: Date.now() - t0, head: 'aff' } as any; }
  }
  return { ok: false, why: 'aff: none', ms: Date.now() - t0 };
}
function tryCutInv(c: C, op: string, nk: number): CutRes {
  if (process.env.LCATCUT === '1' && op === 'lcat' && nk === 2) { const rl = tryLcatSplit(c); if (rl.ok) return rl; }
  if (process.env.IFCUT === '1' && op === 'if' && nk === 3) { const ri = tryIfCut(c); if (ri.ok) return ri; }
  const t0 = Date.now(); if (!INV_OPS.has(op) || c.depth >= MAXD || (op === 'call' && nk !== 1)) return { ok: false, why: 'inv: op' };
  const reg = typeReg(c); const hyps = hypsFor(op, c, reg); if (!hyps.length) return { ok: false, why: 'inv: no hyp' };
  const resKey = c.outs.map(ser).join('|'); const nr = c.outs.length;
  const freeOf = (ty: string): { e: E; col: V[] }[] => {
    const L: { e: E; col: V[] }[] = [];
    c.types.forEach((t, k) => { if (tkey(t) === ty) L.push({ e: ['var', c.names[k]], col: c.ins.map(a => a[k]) }); });
    const lit = (v: any) => { L.push({ e: ['lit', ty === 'num' ? toJ(v) : v], col: new Array(nr).fill(v) }); };
    if (ty === 'num') [0, 1, 2, -1, 10].forEach(lit);
    else if (ty === 'bool') { lit(true); lit(false); }
    else if (ty === 'str') {
      const o = c.outs as string[]; if (nr && o.every(x => typeof x === 'string')) { let p = o[0]; for (const x of o) { let i = 0; while (i < p.length && i < x.length && p[i] === x[i]) i++; p = p.slice(0, i); } if (p) lit(p); let q = o[0]; for (const x of o) { let i = 0; while (i < q.length && i < x.length && q[q.length - 1 - i] === x[x.length - 1 - i]) i++; q = q.slice(q.length - i); } if (q) lit(q); }
      lit(' '); lit(','); lit('');
    } else if (tyIsList(ty)) { L.push({ e: ['list', (parseT(ty) as any).list], col: new Array(nr).fill([]) }); }
    return L.slice(0, 14);
  };
  for (const h of hyps) {
    const n = h.argTys.length; if (nk > n) continue;
    for (const hm of masks(n, nk)) {
      const hole = new Set(hm); const freePos = [...Array(n).keys()].filter(i => !hole.has(i));
      const fl = freePos.map(p => freeOf(h.argTys[p])); if (fl.some(l => !l.length)) continue;
      const fcombos: { e: E; col: V[] }[][] = []; const fr = (k: number, cur: any[]) => { if (fcombos.length > 60) return; if (k === fl.length) { fcombos.push(cur); return; } for (const x of fl[k]) fr(k + 1, [...cur, x]); }; fr(0, []);
      for (const fc of fcombos) {
        const fcol = new Map<number, V[]>(); freePos.forEach((p, k) => fcol.set(p, fc[k].col));
        const full: V[][] = []; let bad = false;
        for (const p of hm) { const col = op === 'call' ? callInvCol(h.build(Array(n).fill(['lit', 0]))[1] as number, p, n, (q, r) => fcol.get(q)![r], c, h.argTys[p]) : invCol(op, p, n, (q, r) => fcol.get(q)![r], c.outs, c.resTy); if (!col) { bad = true; break; } full.push(col); }
        if (bad) continue;
        const args: E[] = new Array(n); hm.forEach((p, j) => args[p] = ['var', '__h' + j]); freePos.forEach((p, k) => args[p] = fc[k].e);
        const tmpl = h.build(args);
        if (!colsOk(tmpl, c, full, [], nr)) continue;
        { const anc = new Set<string>([resKey]); const parts = c.id.split('.'); for (let k = 1; k < parts.length; k++) { const a2 = concepts.get(parts.slice(0, k).join('.')); if (a2) anc.add(a2.outs.map(ser).join('|')); }
          if (full.some(col => anc.has(col.map(ser).join('|')))) continue; }   // child as hard as parent / an ancestor: no progress
        const kids: { cid: string; ty: T }[] = []; const kidIds: string[] = [];
        hm.forEach((p, j) => { const ty = parseT(h.argTys[p]); const cid = c.id + '.' + (c.kids?.length ?? 0) + '_' + j; kidIds.push(cid);
          const kc: C = { id: cid, fn: c.fn, names: c.names, types: c.types, resTy: ty, ins: c.ins, outs: full[j], depth: c.depth + 1, state: 'open', tried: 0 }; concepts.set(cid, kc); kids.push({ cid, ty }); });
        const sk = subst(tmpl, Object.fromEntries(kidIds.map((id, j) => ['__h' + j, ['hole', id]])));
        c.state = 'cut'; c.skel = sk; c.kids = kidIds; c.uses = [...callsIn(sk)]; c.pools = null; c.ctx = null;
        return { ok: true, kids, uses: c.uses, tests: 0, ms: Date.now() - t0, src: 'inv' } as any;
      }
    }
  }
  return { ok: false, why: 'inv: none', ms: Date.now() - t0 };
}

function tryLeaf(c: C): CutRes {
  const t0 = Date.now(); stats.leafCalls++;
  const pools = ensurePools(c, 'leaf', 0); const rk = tkey(c.resTy); const nrow = Math.min(NG, c.outs.length);
  const key = c.outs.slice(0, nrow).map(ser).join('|');
  const l = (pools.get(rk) ?? []).filter((x: Cand) => x.key === key && !peelTok(x.t)).sort((a: Cand, b: Cand) => a.size - b.size || a.cost - b.cost);
  for (const x of l) {
    const e = candE(x, c); if (!e) continue; let col: V[]; try { col = evalCol(e, c); } catch { continue; }
    let ok = true; for (let r = 0; r < c.outs.length; r++) if (!same(col[r], c.outs[r])) { ok = false; break; }
    if (!ok) continue;
    clog({ k: 'leaf_pool', cid: c.id, tab: tableOf(c), expr: e });
    c.state = 'leaf'; c.expr = e; c.uses = [...callsIn(e)]; c.pools = null; c.ctx = null;
    return { ok: true, kids: [], uses: c.uses, ms: Date.now() - t0, head: String(e[0]) } as any;
  }
  return { ok: false, why: 'no realisation of this table', ms: Date.now() - t0 };
}

function holds(c: C, st: any): boolean {
  const map = new Map<string, V>(); c.ins.forEach((r, i) => map.set(r.map(ser).join('|'), c.outs[i]));
  const bb = wrapFn('x', c.types as any, c.resTy as any, (...a: V[]) => { const k = a.map(ser).join('|'); if (!map.has(k)) throw new Error('unseen'); return map.get(k); });
  try { return check(st, { bb, inputs: c.ins, minApplicable: 3 }).status === 'holds'; } catch { return false; }
}

// ---- final: assemble, own check, hidden judge
function assemble(cid: string): E | null {
  const c = concepts.get(cid)!; if (c.state === 'leaf') return c.expr!; if (c.state !== 'cut') return null;
  const go = (x: any): any => { if (!Array.isArray(x)) return x; if (x[0] === 'hole') return assemble(x[1]); if (x[0] === 'lit') return x; if (x[0] === 'rec') { const o = []; for (const [f, y] of x[1]) { const z = go(y); if (z === null) return null; o.push([f, z]); } return ['rec', o]; } const o: any[] = []; for (const y of x) { const z = Array.isArray(y) ? go(y) : y; if (z === null) return null; o.push(z); } return o; };
  return go(c.skel);
}
function finish(seed: number) {
  if (CUTLOG) for (const c of concepts.values()) if (c.state === 'open') clog({ k: 'open', cid: c.id, depth: c.depth, tried: c.tried, tab: tableOf(c, 12) });
  const built = new Map<number, E>(); const out: any[] = [];
  const roots = [...concepts.values()].filter(c => c.id.startsWith('F') && !c.id.includes('.'));
  roots.sort((a, b) => a.fn - b.fn);
  const repoB: Fn[] = fns.map(f => ({ ...f }));
  let nwrong = 0;
  for (const c of roots) {
    const j = c.fn; const e = assemble(c.id); const rec: any = { fn: j, built: false, own_ok: false, right: false, why: '', size: 0 };
    if (!e) { rec.why = 'open concepts left'; out.push(rec); continue; }
    const cs = callsIn(e); if ([...cs].some(k => !built.has(k))) { rec.why = 'a called function is not built'; out.push(rec); continue; }
    rec.built = true;
    repoB[j] = { ...fns[j], body: e }; const memoB = new Map<number, E>();
    const bi = repoInl(repoB, e, memoB); const pr = progOf(fns, fns[j], memo);
    // the loop's OWN check: 4000 random + edge + scale pool and its edge questions vs the old function
    let cex: any[] = []; try { const { pool, poolOut } = makePool2(pr, seed + j); cex = counterExamples2(pr, bi, pool, poolOut, rng(seed + j * 3), 12, [...calleeBodies(j, fns[j].body), ...calleeBodies(j, e, repoB)]); } catch (er: any) { rec.why = 'own check error ' + String(er?.message).slice(0, 60); out.push(rec); continue; }
    if (cex.length) { if (process.env.CEXROUND) { const ex = EXTRA.get(j) ?? []; const sk = new Set(ex.map(x => ser(x[0]))); for (const [xa, xw] of cex) if ((xw as any) !== '<threw>' && !sk.has(ser(xa))) ex.push([xa, xw]); EXTRA.set(j, ex.slice(-60)); } rec.why = 'own check found ' + cex.length + ' differences'; rec.built = true; rec.own_ok = false; out.push(rec); continue; }
    rec.own_ok = true; built.set(j, e);
    const jr = judgeFinal(pr, bi, seed + j, c.ins, c.outs);
    rec.right = jr.right; rec.where = jr.where; if (!jr.right) { rec.diff = String(jr.diff).slice(0, 300); rec.built_expr = JSON.stringify(e).slice(0, 1500); rec.orig_body = JSON.stringify(fns[j].body).slice(0, 1500); } if (!jr.right) { nwrong++; rec.why = 'JUDGE: differs at ' + jr.where; }
    if (jr.right) { const j2 = judgeFinal(pr, bi, seed + j + 99991, c.ins, c.outs); rec.rejudge_diff = !j2.right; }
    out.push(rec);
  }
  return { fns: out, wrong: nwrong };
}

// ---- protocol
async function main() {
  M = Model.load(HEADMODEL);
  const rl = createInterface({ input: process.stdin });
  for await (const line of rl) {
    if (!line.trim()) continue; let q: any; try { q = JSON.parse(line); } catch { continue; }
    let r: any; const _tc = Date.now();
    try {
      switch (q.cmd) {
        case 'rules': { const c = concepts.get(q.cid)!; const j = c.fn; const copy: number[] = [], pass: number[] = [], wrapper: number[] = [];
          const tk = (x: any[]) => x.map(t => tkey(t)).join(',');
          for (const f of fns) { if (f.id >= j || fnPart(f.id) !== fnPart(j)) continue;
            let o: (a: V[]) => V; try { o = oracleFn(f.id); } catch { continue; }
            if (tk(f.params.map((p: any) => p[1])) === tk(c.types) && tkey(f.ret) === tkey(c.resTy)) { let ok = true; try { for (let r = 0; r < c.ins.length && ok; r++) if (!same(o(c.ins[r]), c.outs[r])) ok = false; } catch { ok = false; } if (ok) copy.push(f.id); }
            if (f.params.length === 1 && tkey(f.params[0][1]) === tkey(c.resTy) && tkey(f.ret) === 'bool') { let ok = true; try { for (let r = 0; r < c.outs.length && ok; r++) if (o([c.outs[r]]) !== true) ok = false; } catch { ok = false; } if (ok) pass.push(f.id); }
            if (f.params.length === 1 && tkey(f.params[0][1]) === tkey(c.resTy) && tkey(f.ret) === tkey(c.resTy)) { let ok = true; try { for (let r = 0; r < c.outs.length && ok; r++) if (!same(o([c.outs[r]]), c.outs[r])) ok = false; } catch { ok = false; } if (ok) wrapper.push(f.id); } }
          r = { ok: true, copy, pass, wrapper }; break; }
        case 'timing': r = { ok: true, TM, stats, dupTry: DUP, cpu: process.cpuUsage() }; break;
        case 'init': SIG = JSON.parse(readFileSync(q.sigbank, 'utf8')); r = { ok: true }; break;
        case 'open': { const parts: [string, number][] = q.parts; partStarts = []; let n = 0; for (const [file, idx] of parts) { partStarts.push(n); const d = JSON.parse(readFileSync(file, 'utf8')); n += fnsOf(d.graphs[idx]).length; fileCache.set(file, d); } const f = openProject(parts); r = { ok: true, fns: f }; break; }
        case 'root': { const c = makeRoot(q.fn); r = { ok: true, cid: c.id, n: c.ins.length, ty: c.resTy }; break; }
        case 'tab': { const c = concepts.get(q.cid)!; const n = Math.min(q.n ?? 200, c.ins.length); r = { ok: true, names: c.names, types: c.types, ty: c.resTy, cases: c.ins.slice(0, n).map((a, i) => ({ in: a.map(toW), out: toW(c.outs[i]) })) }; break; }
        case 'dcheck': { // decoder candidates: fit on visible rows / all rows
          const c = concepts.get(q.cid)!; const rows = c.ins.length; const res: any[] = [];
          for (const e of q.cands) {
            let ie: any = e; try { if (JSON.stringify(e).includes('"call"')) ie = inlE(e); } catch {} const run = (i: number) => { const env: any = {}; c.names.forEach((nm, k) => env[nm] = c.ins[i][k]); try { return evalA(ie, env); } catch { return { __err: 1 }; } };
            const bad1 = (i: number) => { const o: any = run(i); return !!(o && o.__err) || !same(o, c.outs[i]); };
            let v = true; for (const i of q.vis) if (bad1(i)) { v = false; break; }
            const rr: any = { v, a: false, bad: [] };
            if (v) { for (let i = 0; i < rows && rr.bad.length < 6; i++) if (bad1(i)) rr.bad.push(i); rr.a = rr.bad.length === 0; }
            res.push(rr);
          }
          r = { ok: true, res }; break; }
        case 'callees': { const c = concepts.get(q.cid)!; const K = q.k ?? 32; const out: any[] = [];
          for (let id = c.fn - 1; id >= 0 && out.length < K; id--) { const f = fns[id]; if (!f || fnPart(f.id) !== fnPart(c.fn)) continue;
            let rr = CALLROWS.get(id); if (!rr) { try { rr = rootRows2(id); } catch { continue; } CALLROWS.set(id, rr); }
            const n = rr.rows.length; const pick: number[] = []; for (let i = 0; i < Math.min(10, n); i++) pick.push(Math.floor(i * n / Math.min(10, n)));
            out.push({ id, ptypes: f.params.map((p: any) => p[1]), ret: f.ret, rows: pick.map(i => ({ in: rr!.rows[i].map(toW), out: toW(rr!.outs[i]) })), pnames: f.params.map((p: any) => p[0]) }); }
          r = { ok: true, callees: out }; break; }
        case 'daccept': { const c = concepts.get(q.cid)!; clog({ k: 'leaf_dec', cid: c.id, expr: q.expr }); c.state = 'leaf'; c.expr = q.expr; c.uses = [...callsIn(q.expr)]; c.pools = null; c.ctx = null; c.tried++; r = { ok: true, uses: c.uses }; break; }
        case 'try': {
          if (process.env.CUTINV === '1' && q.nk > 0) { const ci = concepts.get(q.cid)!; const ri: any = tryCutInv(ci, q.op, q.nk); if (ri.ok) { ci.tried++; ri.kids = ri.kids.map((k: any) => ({ cid: k.cid, ty: k.ty })); tadd('try_inv_ok', ri.ms); r = ri; break; } }
          if (process.env.AFFLEAF === '1' && q.nk === 0) { const ci: any = concepts.get(q.cid)!; if (ci.state === 'open') { const ra: any = tryAffineLeaf(ci); if (ra.ok) { ci.tried++; r = ra; if (process.env.EDGELOG) appendFileSync(process.env.EDGELOG, JSON.stringify({ aff: q.cid, e: ci.expr }) + String.fromCharCode(10)); break; } } }
          if (process.env.EDGECUT === '1' && q.nk > 0) { const ci: any = concepts.get(q.cid)!; if (ci.state === 'open' && !ci.edgeTried && ((ci.nfailE = (ci.nfailE ?? 0) + 1) >= Number(process.env.EDGEAFTER ?? 1))) { ci.edgeTried = true; const re: any = tryEdgeCut(ci); if (process.env.EDGELOG) appendFileSync(process.env.EDGELOG, JSON.stringify({ cid: q.cid, nr: ci.outs?.length, ok: re.ok, why: re.why, cond: re.cond, nT: re.nT, op: q.op, nk: q.nk }) + '\n'); if (re.ok) { ci.tried++; re.kids = re.kids.map((k: any) => ({ cid: k.cid, ty: k.ty })); tadd('try_edge_ok', re.ms); console.error('EDGECUT ok', q.cid, re.cond, re.nT); r = re; break; } } }
          if (process.env.EDGELATE && q.nk > 0) { const ci: any = concepts.get(q.cid)!; if (ci.state === 'open' && ci.edgeTried && !ci.edgeTried2 && ((ci.nfailL = (ci.nfailL ?? 0) + 1) >= Number(process.env.EDGELATE))) { ci.edgeTried2 = true; const re: any = tryEdgeCut(ci, true); if (re.ok) { ci.tried++; re.kids = re.kids.map((k: any) => ({ cid: k.cid, ty: k.ty })); tadd('try_edge_ok', re.ms); console.error('EDGELATE ok', q.cid, re.cond, re.nT); r = re; break; } } }
          if (process.env.NOPOOL === '1' && process.env.IFCUT === '2' && q.nk !== 1 && !(concepts.get(q.cid) as any).ifTried && (((concepts.get(q.cid) as any).nfail = ((concepts.get(q.cid) as any).nfail ?? 0) + 1) >= Number(process.env.IFAFTER ?? 4))) { const ci = concepts.get(q.cid)!; (ci as any).ifTried = true; const ri: any = tryIfCut(ci); if (ri.ok) { ri.kids = ri.kids.map((k: any) => ({ cid: k.cid, ty: k.ty })); tadd('try_if_ok', ri.ms); r = ri; break; } }
          if (process.env.NOPOOL === '1') { r = { ok: false, why: 'nopool' }; break; }
          const c = concepts.get(q.cid)!; curS = (q.nk === 0 && q.ms) ? Number(q.ms) : GEN_MAXS; const _k = 'T|' + q.nk + '|' + q.op + '|' + c.ins.map(a => a.map(ser).join(',')).join(';') + '|' + c.outs.map(ser).join(';') + '|' + c.names.join(','); const _t0 = Date.now(); let res = q.nk === 0 ? tryLeaf(c) : tryCut(c, q.op, q.nk); c.tried++;
          if (!res.ok && (c as any).fromCache && process.env.RETRY !== '0') { (c as any).fromCache = false; c.pools = null; c.ctx = null; DUP.retry++; res = q.nk === 0 ? tryLeaf(c) : tryCut(c, q.op, q.nk); }
          tadd('try_nk'+(q.nk>0?'cut':'leaf')+(res.ok?'_ok':'_fail'), Date.now() - _t0); if (q.nk>0) tadd('cut_tests'+(res.ok?'_ok':'_fail'), (res as any).tests ?? 0); DUP.try++; if (seenKeys.has(_k)) { DUP.tryHit++; DUP.tryMsHit += Date.now() - _t0; } else seenKeys.set(_k, 1);
          if (res.ok) res.kids = (res.kids ?? []).map((k: any) => ({ cid: k.cid, ty: k.ty }));
          r = res; break;
        }
        case 'verify': { const c = concepts.get(q.cid)!; const ok: string[] = []; for (const s of q.sigs) { const cands = SIG[s] ?? []; if (cands.some(st => holds(c, st))) ok.push(s); } r = { ok: true, sigs: ok }; break; }
        case 'verifyN': { const res: any[] = []; for (const it of q.items) { const c = concepts.get(it.cid)!; const ok: string[] = []; for (const sg of it.sigs) { const cands = SIG[sg] ?? []; if (cands.some(st => holds(c, st))) ok.push(sg); } res.push(ok); } r = { ok: true, res }; break; }
        case 'clearextra': EXTRA.clear(); r = { ok: true }; break;
        case 'finish': r = { ok: true, ...finish(q.seed ?? 1) }; break;
        case 'pool': { const c = concepts.get(q.cid)!; const p = ensurePools(c, 'leaf', 0); const ty = q.ty ?? tkey(c.resTy); r = { ok: true, ty, n: (p.get(ty) ?? []).length, top: (p.get(ty) ?? []).filter((x: Cand) => !q.only || x.t.startsWith(q.only)).slice(0, 60).map((x: Cand) => x.t + ':' + x.size + ':' + x.key.slice(0, 50)), key: c.outs.slice(0, 3).map(ser), types: [...p.keys()] }; break; }
        case 'stats': r = { ok: true, ...stats }; break;
        default: r = { ok: false, why: 'unknown cmd' };
      }
    } catch (e: any) { r = { ok: false, why: 'ERR ' + String(e?.stack ?? e).slice(0, 400) }; }
    tadd(q.cmd, Date.now() - _tc);
    process.stdout.write(JSON.stringify({ id: q.id, ...r }) + '\n');
  }
}
main();
