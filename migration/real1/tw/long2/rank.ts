// long2 ranker: which already-rebuilt functions may help a wish? Found from BEHAVIOUR only (no call hint).
// For a wish (params, ret, oracle) and every library function g: try g on small argument expressions (parameters, a few unary
// ones, literals) over fixed probe inputs, then measure how g's output table relates to the wish's output table:
//   eq (same value), neq (negated bool), sub (g's string output is inside the wish's string output), spearman (rank correlation of
//   size-like projections), mi (mutual information, bias corrected), plus the kinds of the types. A small logistic model, trained
//   on TRAIN repos only (labels = direct calls of the old code in those repos), turns the features into one score.
import { evalA, same, ser, tkey, LN, LS, LR, REC, rng, randVal, NUMLIT, STRLIT } from '../core1/core.ts';
import type { T, V, E, Env } from '../core1/core.ts';
import { readFileSync, existsSync } from 'node:fs';

export const NPROBE = Number(process.env.RPROBE ?? 40);
export const NF = 18;
const KINDS = ['num', 'bool', 'str', 'list', 'rec'];
const kindOf = (t: T): number => typeof t === 'string' ? KINDS.indexOf(t) : 'list' in t ? 3 : 4;
const proj = (v: V): number | null => typeof v === 'number' ? (isFinite(v) ? v : null) : typeof v === 'boolean' ? (v ? 1 : 0) : typeof v === 'string' ? v.length : Array.isArray(v) ? v.length : (v && typeof v === 'object' && typeof (v as any).a === 'number' && isFinite((v as any).a)) ? (v as any).a : null;

// ---- interning of values to small ints (fast equality / counting) ----
const intern = new Map<string, number>();
const code = (v: V | undefined): number => { if (v === undefined) return -1; const k = ser(v); let c = intern.get(k); if (c === undefined) { c = intern.size; intern.set(k, c); if (intern.size > 2_000_000) intern.clear(); } return c; };

type PoolE = { e: E; hasVar: boolean; v: (V | undefined)[] };
type SigInfo = { probes: V[][]; pools: Map<string, PoolE[]> };
const sigCache = new Map<string, SigInfo>();
const hashS = (s: string) => { let h = 7; for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0; return h; };
export const sigKey = (params: [string, T][]) => params.map(p => tkey(p[1])).join(',');
export function sigInfo(params: [string, T][]): SigInfo {
  const key = sigKey(params); let s = sigCache.get(key); if (s) return s;
  const R = rng(hashS(key) + 12345);
  const probes: V[][] = []; for (let i = 0; i < NPROBE; i++) probes.push(params.map(([, t]) => randVal(t, R)));
  const names = params.map((_, i) => 'p' + i);
  const raw: [T, E, boolean][] = [];
  const types: T[] = ['num', 'str', LN, LS, LR, REC, 'bool'];
  for (const t of types) {
    if (t === 'num') for (const v of NUMLIT) raw.push([t, ['lit', v], false]);
    if (t === 'str') for (const v of STRLIT) raw.push([t, ['lit', v], false]);
    if (t === 'bool') raw.push([t, ['lit', true], false], [t, ['lit', false], false]);
    if (typeof t === 'object' && 'list' in t) raw.push([t, ['list', t.list], false]);
  }
  params.forEach(([, t], i) => {
    const x: E = ['var', names[i]]; raw.push([t, x, true]);
    if (t === 'num') { raw.push(['num', ['neg', x], true], ['num', ['floor', x], true], [LN, ['list', 'num', x], true]); }
    else if (t === 'str') { raw.push(['num', ['slen', x], true], [LS, ['list', 'str', x], true]); }
    else if (t === 'bool') raw.push(['bool', ['not', x], true]);
    else if (typeof t === 'object' && 'list' in t) raw.push(['num', ['llen', x], true]);
    else if (typeof t === 'object' && 'rec' in t) raw.push(['num', ['get', x, 'a'], true], ['str', ['get', x, 'b'], true], [LR, ['list', REC, x], true]);
  });
  const pools = new Map<string, PoolE[]>();
  for (const [t, e, hasVar] of raw) {
    const v = probes.map(a => { const env: Env = {}; names.forEach((n, i) => env[n] = a[i]); try { return evalA(e, env); } catch { return undefined; } });
    const k = tkey(t); if (!pools.has(k)) pools.set(k, []); pools.get(k)!.push({ e, hasVar, v });
  }
  s = { probes, pools }; sigCache.set(key, s); return s;
}

// ---- per (library function, signature) cache of g's output tables over all argument tuples ----
export type LibFn = { id: number; ptypes: T[]; ret: T; fn: (...a: V[]) => V; ver: number };
type TupleRow = { c: Int32Array; r: Float64Array | null; vals: (V | undefined)[] };
const tupCache = new Map<string, { ver: number; rows: TupleRow[] }>();
const TCAP = 150;
function rank(x: number[]): Float64Array {   // average ranks
  const n = x.length; const idx = x.map((_, i) => i).sort((a, b) => x[a] - x[b]); const r = new Float64Array(n);
  for (let i = 0; i < n;) { let j = i; while (j + 1 < n && x[idx[j + 1]] === x[idx[i]]) j++; const m = (i + j) / 2; for (let k = i; k <= j; k++) r[idx[k]] = m; i = j + 1; }
  return r;
}
function tuplesFor(g: LibFn, info: SigInfo, sk: string): TupleRow[] {
  const key = g.id + '|' + sk; const h = tupCache.get(key); if (h && h.ver === g.ver) return h.rows;
  const lists = g.ptypes.map(t => info.pools.get(tkey(t)) ?? []);
  const rows: TupleRow[] = [];
  if (lists.every(l => l.length)) {
    const idx = lists.map(() => 0); let count = 0;
    const R = rng(g.id * 7 + 1); const total = lists.reduce((a, l) => a * l.length, 1);
    const pick: number[][] = [];
    if (total <= TCAP) { const rec = (d: number, cur: number[]) => { if (d === lists.length) { pick.push(cur); return; } for (let i = 0; i < lists[d].length; i++) rec(d + 1, [...cur, i]); }; rec(0, []); }
    else { const seen = new Set<string>(); while (pick.length < TCAP) { const t = lists.map(l => R.int(l.length)); const k = t.join(','); if (!seen.has(k)) { seen.add(k); pick.push(t); } } }
    for (const t of pick) {
      if (!t.some((i, d) => lists[d][i].hasVar)) continue;
      const vals: (V | undefined)[] = [];
      for (let p = 0; p < NPROBE; p++) { const args = t.map((i, d) => lists[d][i].v[p]); if (args.some(a => a === undefined)) { vals.push(undefined); continue; } try { vals.push(g.fn(...(args as V[]))); } catch { vals.push(undefined); } }
      const c = Int32Array.from(vals.map(code)); const nums = vals.map(v => v === undefined ? null : proj(v));
      rows.push({ c, r: nums.every(x => x !== null) ? rank(nums as number[]) : null, vals }); count++;
    }
  }
  tupCache.set(key, { ver: g.ver, rows }); if (tupCache.size > 200000) tupCache.clear();
  return rows;
}


// ---- exact wrapper fit: o == op(v, e) with e from the small pool (the shapes a caller can put around a call) ----
type Op = (v: any, e: any) => V;
const bin = (a: any, b: any, f: (x: any, y: any) => V): V => f(a, b);
const NUMOPS: [string, Op][] = [['add', (v, e) => v + e], ['sub', (v, e) => v - e], ['rsub', (v, e) => e - v], ['mul', (v, e) => v * e], ['div', (v, e) => v / e], ['rdiv', (v, e) => e / v], ['mod', (v, e) => v % e], ['rmod', (v, e) => e % v], ['lt', (v, e) => v < e], ['gt', (v, e) => e < v], ['le', (v, e) => v <= e], ['ge', (v, e) => e <= v], ['eq', (v, e) => v === e]];
const STROPS: [string, Op][] = [['cat', (v, e) => v + e], ['rcat', (v, e) => e + v], ['eq', (v, e) => v === e], ['lt', (v, e) => v < e], ['gt', (v, e) => e < v]];
const UN: { [k: string]: [string, (v: any) => V][] } = {
  num: [['neg', v => -v], ['floor', v => Math.floor(v)]], str: [['slen', v => v.length]], bool: [['not', v => !v]], list: [['llen', v => v.length]], rec: [['ga', v => v.a], ['gb', v => v.b]],
};
function bestWrap(w: Wish, g: LibFn, row: TupleRow, info: SigInfo, n: number): number {
  const gk = kindOf(g.ret); const kn = KINDS[gk]; let best = 0;
  const fit = (f: (i: number) => V | undefined) => { let ok = 0, bad = 0; const lim = Math.floor(n * 0.5); for (let i = 0; i < n; i++) { if (i === 8 && bad > 2) return 0; const o = w.o[i]; let r: V | undefined; try { r = f(i); } catch { r = undefined; } if (r !== undefined && o !== undefined && same(r, o)) ok++; else if (++bad > lim) return 0; } return ok / n; };
  const vals = row.vals;
  for (const [, u] of UN[kn] ?? []) best = Math.max(best, fit(i => vals[i] === undefined ? undefined : u(vals[i])));
  let ops: [string, Op][] = [], pool: PoolE[] = [];
  if (kn === 'num') { ops = NUMOPS; pool = info.pools.get('num') ?? []; }
  else if (kn === 'str') { ops = STROPS; pool = info.pools.get('str') ?? []; }
  else if (kn === 'bool') { ops = [['and', (v, e) => v ? e : false], ['or', (v, e) => v ? true : e]]; pool = info.pools.get('bool') ?? []; }
  else if (kn === 'list') { ops = [['cat', (v, e) => [...v, ...e]], ['rcat', (v, e) => [...e, ...v]]]; pool = info.pools.get(tkey(g.ret)) ?? []; }
  if (kn === 'str') for (const e of info.pools.get('num') ?? []) best = Math.max(best, fit(i => vals[i] === undefined || e.v[i] === undefined ? undefined : (() => { const s = vals[i] as string, k = e.v[i] as number; return Math.floor(k) >= 0 && Math.floor(k) < s.length ? s[Math.floor(k)] : ''; })() as V));
  for (const [, op] of ops) for (const e of pool) { if (best >= 0.999) return best; best = Math.max(best, fit(i => (vals[i] === undefined || e.v[i] === undefined) ? undefined : op(vals[i], e.v[i]))); }
  if (kn === 'bool') {   // if(call, a, b): each branch matches some pool expression of the wish's type
    const pl = info.pools.get(tkey(w.ret)) ?? []; let bt = 0, bf = 0, nt = 0, nf = 0;
    for (let i = 0; i < n; i++) if (vals[i] === true) nt++; else if (vals[i] === false) nf++;
    if (nt && nf) {
      for (const e of pl) { let a = 0, b = 0; for (let i = 0; i < n; i++) { if (e.v[i] === undefined || w.o[i] === undefined || !same(e.v[i] as V, w.o[i] as V)) continue; if (vals[i] === true) a++; else if (vals[i] === false) b++; } bt = Math.max(bt, a); bf = Math.max(bf, b); }
      best = Math.max(best, (bt + bf) / n);
    }
  }
  return best;
}

// ---- features of one (wish, g) pair ----
export type Wish = { params: [string, T][]; ret: T; o: (V | undefined)[] };
export function makeWish(params: [string, T][], ret: T, oracle: (a: V[]) => V): Wish {
  const info = sigInfo(params); const o = info.probes.map(a => { try { return oracle(a); } catch { return undefined; } });
  return { params, ret, o };
}
const entropy = (cnt: Map<number, number>, n: number) => { let H = 0; for (const c of cnt.values()) { const p = c / n; H -= p * Math.log2(p); } return H; };
export function features(w: Wish, g: LibFn, wrap = false): number[] {
  const info = sigInfo(w.params); const sk = sigKey(w.params);
  const rows = tuplesFor(g, info, sk);
  const f = new Array(NF).fill(0);
  const gk = kindOf(g.ret), tk = kindOf(w.ret);
  f[0] = tkey(g.ret) === tkey(w.ret) ? 1 : 0; f[1 + gk] = 1; // 1..5: g.ret kind one-hot
  f[6] = tk === gk ? 1 : 0; f[7] = rows.length ? 1 : 0;
  if (!rows.length) return f;
  const n = w.o.length; const oc = Int32Array.from(w.o.map(code)); const on = w.o.map(v => v === undefined ? null : proj(v));
  const orank = on.every(x => x !== null) ? rank(on as number[]) : null;
  const sameType = tkey(g.ret) === tkey(w.ret); const strs = typeof w.ret === 'string' && w.ret === 'str' && g.ret === 'str';
  // entropy of o
  const co = new Map<number, number>(); for (const c of oc) co.set(c, (co.get(c) ?? 0) + 1); const Ho = entropy(co, n);
  let eq = 0, neq = 0, sub = 0, sp = 0, mi = 0, dv = 0, wf = 0; const base = Math.max(...co.values()) / n;
  for (const row of rows) {
    const c = row.c; const kv = new Set<number>(); let valid = 0;
    for (let i = 0; i < n; i++) { if (c[i] >= 0) { valid++; kv.add(c[i]); } }
    if (valid < n * 0.6 || kv.size < 2) continue;
    if (sameType) { let e = 0; for (let i = 0; i < n; i++) if (c[i] === oc[i] && c[i] >= 0) e++; let ex = 0; const cvv = new Map<number, number>(); for (let i = 0; i < n; i++) if (c[i] >= 0) cvv.set(c[i], (cvv.get(c[i]) ?? 0) + 1); for (const [k, q] of cvv) ex += (q / n) * ((co.get(k) ?? 0) / n); eq = Math.max(eq, (e / n - ex) / (1 - ex + 1e-9)); }
    if (g.ret === 'bool' && w.ret === 'bool') { let e = 0; for (let i = 0; i < n; i++) if (c[i] >= 0 && oc[i] >= 0 && row.vals[i] === !w.o[i]) e++; neq = Math.max(neq, e / n); }
    if (strs) { let e = 0; for (let i = 0; i < n; i++) { const v = row.vals[i], o = w.o[i]; if (typeof v === 'string' && typeof o === 'string' && v.length > 0 && o.includes(v)) e++; } sub = Math.max(sub, e / n); }
    if (orank && row.r) { let ma = 0, mb = 0; for (let i = 0; i < n; i++) { ma += orank[i]; mb += row.r[i]; } ma /= n; mb /= n; let sab = 0, saa = 0, sbb = 0; for (let i = 0; i < n; i++) { const a = orank[i] - ma, b = row.r[i] - mb; sab += a * b; saa += a * a; sbb += b * b; } if (saa > 0 && sbb > 0) sp = Math.max(sp, Math.abs(sab / Math.sqrt(saa * sbb))); }
    // mutual information (plug-in, Miller-Madow style bias correction)
    const cv = new Map<number, number>(), cj = new Map<number, number>(); let nv = 0;
    for (let i = 0; i < n; i++) if (c[i] >= 0) { nv++; cv.set(c[i], (cv.get(c[i]) ?? 0) + 1); const k = c[i] * 4194301 + oc[i]; cj.set(k, (cj.get(k) ?? 0) + 1); }
    const Hv = entropy(cv, nv), Hj = entropy(cj, nv); const co2 = new Map<number, number>(); for (let i = 0; i < n; i++) if (c[i] >= 0) co2.set(oc[i], (co2.get(oc[i]) ?? 0) + 1);
    const Ho2 = entropy(co2, nv); const I = Hv + Ho2 - Hj; const corr = (cv.size - 1) * (co2.size - 1) / (2 * nv * Math.LN2);
    const miN = Ho2 > 0.01 ? Math.max(0, I - corr) / Ho2 : 0; mi = Math.max(mi, miN);
    dv = Math.max(dv, kv.size / n);
    if (wrap && kv.size >= 2) wf = Math.max(wf, bestWrap(w, g, row, info, n));
  }
  f[8] = eq; f[9] = neq; f[10] = sub; f[11] = sp; f[12] = mi; f[13] = dv; f[14] = Ho / 5.3; f[15] = eq > 0.1 ? 1 : 0; const wa = Math.max(0, (wf - base) / (1 - base + 1e-9)); f[16] = wa; f[17] = wa > 0.95 ? 1 : 0;
  return f;
}

// ---- logistic model ----
export type Model = { w: number[]; b: number; mu: number[]; sd: number[] };
export const sigmoid = (z: number) => 1 / (1 + Math.exp(-z));
export function score(m: Model, f: number[]): number { let z = m.b; for (let i = 0; i < f.length; i++) z += m.w[i] * (f[i] - m.mu[i]) / m.sd[i]; return z; }
export function train(X: number[][], y: number[], epochs = 400, lr = 0.2, l2 = 1e-3): Model {
  const d = X[0].length; const mu = new Array(d).fill(0), sd = new Array(d).fill(1);
  for (let j = 0; j < d; j++) { let s = 0; for (const x of X) s += x[j]; mu[j] = s / X.length; let v = 0; for (const x of X) v += (x[j] - mu[j]) ** 2; sd[j] = Math.sqrt(v / X.length) || 1; }
  const pos = y.reduce((a, b) => a + b, 0), neg = y.length - pos; const wp = neg / Math.max(1, pos);
  const w = new Array(d).fill(0); let b = 0;
  for (let ep = 0; ep < epochs; ep++) {
    const gw = new Array(d).fill(0); let gb = 0;
    for (let i = 0; i < X.length; i++) { let z = b; for (let j = 0; j < d; j++) z += w[j] * (X[i][j] - mu[j]) / sd[j]; const p = sigmoid(z); const wt = y[i] ? Math.min(wp, 30) : 1; const e = (p - y[i]) * wt; for (let j = 0; j < d; j++) gw[j] += e * (X[i][j] - mu[j]) / sd[j]; gb += e; }
    for (let j = 0; j < d; j++) w[j] -= lr * (gw[j] / X.length + l2 * w[j]); b -= lr * gb / X.length;
  }
  return { w, b, mu, sd };
}
export const SHORT = Number(process.env.SHORT ?? 30);
export type Models = { m1: Model; m2: Model };
export function loadModels(): Models { const p = import.meta.dirname + '/ranker.json'; if (!existsSync(p)) throw new Error('no ranker.json: run node train.ts first'); return JSON.parse(readFileSync(p, 'utf8')); }
// stage 1: cheap features for every library function; stage 2: exact wrapper fit only for the SHORT best, then final order
export function rankLib(ms: Models, w: Wish, lib: LibFn[]): { g: LibFn; s: number }[] {
  const s1 = lib.map(g => ({ g, s: score(ms.m1, features(w, g)) })).sort((a, b) => b.s - a.s || a.g.id - b.g.id);
  const top = s1.slice(0, SHORT).map(x => ({ g: x.g, s: score(ms.m2, features(w, x.g, true)) })).sort((a, b) => b.s - a.s || a.g.id - b.g.id);
  return [...top, ...s1.slice(SHORT).map(x => ({ g: x.g, s: x.s - 100 }))];
}
