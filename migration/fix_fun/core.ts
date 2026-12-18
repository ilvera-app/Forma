// CORE SET v1 (toyworld/core1). Values, types, the 31 core ideas, evaluator A (hand-written JS meaning),
// evaluator B (print to JavaScript, run with node), random values and random programs (seeded).
// JSON format: see FORMAT at the bottom of this file and the report.

// ---------- types ----------
// "num" | "bool" | "str" | {list: T} | {rec: [[field, T], ...]}   (record fields fixed, in this order)
export type T = 'num' | 'bool' | 'str' | { list: T } | { rec: [string, T][] };
export const REC: T = { rec: [['a', 'num'], ['b', 'str']] };      // the one record type used in tests
export const LN: T = { list: 'num' }, LS: T = { list: 'str' }, LR: T = { list: REC };
export const tkey = (t: T): string => typeof t === 'string' ? t : 'list' in t ? 'L<' + tkey(t.list) + '>' : 'R{' + t.rec.map(([f, u]) => f + ':' + tkey(u)).join(',') + '}';
export const teq = (a: T, b: T) => tkey(a) === tkey(b);

// ---------- values (in memory: JS number/boolean/string, arrays, plain objects for records) ----------
export type V = number | boolean | string | V[] | { [f: string]: V };
export function same(a: V, b: V): boolean {           // exact: numbers by Object.is (NaN = NaN, -0 != 0)
  if (typeof a === 'number') return typeof b === 'number' && Object.is(a, b);
  if (typeof a !== 'object') return a === b;
  if (Array.isArray(a)) { if (!Array.isArray(b) || a.length !== b.length) return false; for (let i = 0; i < a.length; i++) if (!same(a[i], b[i])) return false; return true; }
  if (typeof b !== 'object' || Array.isArray(b)) return false;
  const ka = Object.keys(a), kb = Object.keys(b as object); if (ka.length !== kb.length) return false;
  for (const k of ka) if (!(k in (b as object)) || !same(a[k], (b as any)[k])) return false; return true;
}
export function ser(v: V): string {                     // fast exact key of a value
  if (typeof v === 'number') return Object.is(v, -0) ? '-0' : String(v);
  if (typeof v === 'boolean') return v ? 'T' : 'F';
  if (typeof v === 'string') return JSON.stringify(v);
  if (Array.isArray(v)) return '[' + v.map(ser).join(',') + ']';
  return '{' + Object.keys(v).map(k => k + ':' + ser(v[k])).join(',') + '}';
}
// wire JSON of a value: finite non -0 numbers as JSON numbers, others {"$num":"NaN"|"Infinity"|"-Infinity"|"-0"}; records {"$rec":{...}}
export function toJ(v: V): any {
  if (typeof v === 'number') return Number.isNaN(v) ? { $num: 'NaN' } : v === Infinity ? { $num: 'Infinity' } : v === -Infinity ? { $num: '-Infinity' } : Object.is(v, -0) ? { $num: '-0' } : v;
  if (typeof v !== 'object') return v;
  if (Array.isArray(v)) return v.map(toJ);
  const o: any = {}; for (const k of Object.keys(v)) o[k] = toJ(v[k]); return { $rec: o };
}
export function fromJ(j: any): V {
  if (Array.isArray(j)) return j.map(fromJ);
  if (j && typeof j === 'object') { if ('$num' in j) return j.$num === '-0' ? -0 : Number(j.$num); const o: any = {}; for (const k of Object.keys(j.$rec)) o[k] = fromJ(j.$rec[k]); return o; }
  return j;
}

// ---------- expressions: JSON arrays ["idea", ...] ----------
export type E = any[];
export const IDEAS = ['lit', 'var', 'let', 'add', 'sub', 'mul', 'div', 'mod', 'neg', 'floor', 'lt', 'le', 'eq', 'not', 'and', 'or', 'if',
  'cat', 'slen', 'slice', 'sindex', 'sat', 'list', 'llen', 'lget', 'lcat', 'map', 'filter', 'fold', 'rec', 'get'];
export type Prog = { params: [string, T][]; ret: T; body: E };
export type Env = { [name: string]: V };

// ---------- type checker (the legality rule: only well-typed objects exist) ----------
export function typeOf(e: E, ctx: { [n: string]: T }): T {
  const t = (x: E, c = ctx) => typeOf(x, c);
  const need = (x: T, y: T) => { if (!teq(x, y)) throw new Error('type ' + tkey(x) + ' != ' + tkey(y) + ' in ' + JSON.stringify(e)); };
  const k = e[0];
  switch (k) {
    case 'lit': return typeof e[1] === 'number' || (e[1] && typeof e[1] === 'object' && '$num' in e[1]) ? 'num' : typeof e[1] === 'boolean' ? 'bool' : (() => { if (typeof e[1] !== 'string') throw new Error('lit'); return 'str' as T; })();
    case 'var': if (!(e[1] in ctx)) throw new Error('unbound ' + e[1]); return ctx[e[1]];
    case 'let': return t(e[3], { ...ctx, [e[1]]: t(e[2]) });
    case 'add': case 'sub': case 'mul': case 'div': case 'mod': need(t(e[1]), 'num'); need(t(e[2]), 'num'); return 'num';
    case 'neg': case 'floor': need(t(e[1]), 'num'); return 'num';
    case 'lt': case 'le': { const a = t(e[1]); need(t(e[2]), a); if (a !== 'num' && a !== 'str') throw new Error('lt type'); return 'bool'; }
    case 'eq': { const a = t(e[1]); need(t(e[2]), a); if (typeof a !== 'string') throw new Error('eq type'); return 'bool'; }
    case 'not': need(t(e[1]), 'bool'); return 'bool';
    case 'and': case 'or': need(t(e[1]), 'bool'); need(t(e[2]), 'bool'); return 'bool';
    case 'if': { need(t(e[1]), 'bool'); const a = t(e[2]); need(t(e[3]), a); return a; }
    case 'cat': need(t(e[1]), 'str'); need(t(e[2]), 'str'); return 'str';
    case 'slen': need(t(e[1]), 'str'); return 'num';
    case 'slice': need(t(e[1]), 'str'); need(t(e[2]), 'num'); need(t(e[3]), 'num'); return 'str';
    case 'sindex': need(t(e[1]), 'str'); need(t(e[2]), 'str'); return 'num';
    case 'sat': need(t(e[1]), 'str'); need(t(e[2]), 'num'); return 'str';
    case 'list': { for (let i = 2; i < e.length; i++) need(t(e[i]), e[1]); return { list: e[1] }; }
    case 'llen': { const a = t(e[1]); if (typeof a === 'string' || !('list' in a)) throw new Error('llen'); return 'num'; }
    case 'lget': { const a = t(e[1]) as any; if (!a.list) throw new Error('lget'); need(t(e[2]), 'num'); need(t(e[3]), a.list); return a.list; }
    case 'lcat': { const a = t(e[1]) as any; if (!a.list) throw new Error('lcat'); need(t(e[2]), a); return a; }
    case 'map': { const a = t(e[1]) as any; if (!a.list) throw new Error('map'); return { list: t(e[3], { ...ctx, [e[2]]: a.list }) }; }
    case 'filter': { const a = t(e[1]) as any; if (!a.list) throw new Error('filter'); need(t(e[3], { ...ctx, [e[2]]: a.list }), 'bool'); return a; }
    case 'fold': { const a = t(e[1]) as any; if (!a.list) throw new Error('fold'); const ti = t(e[2]); need(t(e[5], { ...ctx, [e[3]]: ti, [e[4]]: a.list }), ti); return ti; }
    case 'rec': return { rec: (e[1] as [string, E][]).map(([f, x]) => [f, t(x)] as [string, T]) };
    case 'get': { const a = t(e[1]) as any; if (!a.rec) throw new Error('get'); const f = a.rec.find((p: any) => p[0] === e[2]); if (!f) throw new Error('field'); return f[1]; }
  }
  throw new Error('unknown idea ' + k);
}

// ---------- evaluator A: JS meaning written out by hand (strings by UTF-16 code units) ----------
const toInt = (x: number) => Number.isNaN(x) ? 0 : !Number.isFinite(x) ? x : Math.trunc(x) + 0;  // ToIntegerOrInfinity (+0 turns -0 into 0)
function sliceA(s: string, i: number, j: number): string {
  const n = s.length; let a = toInt(i), b = toInt(j);
  a = a < 0 ? Math.max(n + a, 0) : Math.min(a, n); b = b < 0 ? Math.max(n + b, 0) : Math.min(b, n);
  let r = ''; for (let k = a; k < b; k++) r += String.fromCharCode(s.charCodeAt(k)); return r;
}
function indexA(s: string, t: string): number {
  for (let i = 0; i + t.length <= s.length; i++) { let ok = true; for (let k = 0; k < t.length; k++) if (s.charCodeAt(i + k) !== t.charCodeAt(k)) { ok = false; break; } if (ok) return i; }
  return -1;
}
function strLt(a: string, b: string): boolean {
  const n = Math.min(a.length, b.length);
  for (let i = 0; i < n; i++) { const x = a.charCodeAt(i), y = b.charCodeAt(i); if (x !== y) return x < y; }
  return a.length < b.length;
}
const isInt = (x: number) => Number.isFinite(x) && Math.floor(x) === x;
export function litV(j: any): V { return fromJ(j); }
export function evalA(e: E, env: Env): V {
  const ev = (x: E, en = env) => evalA(x, en);
  switch (e[0]) {
    case 'lit': return litV(e[1]);
    case 'var': return env[e[1]];
    case 'let': return ev(e[3], { ...env, [e[1]]: ev(e[2]) });
    case 'add': return (ev(e[1]) as number) + (ev(e[2]) as number);
    case 'sub': return (ev(e[1]) as number) - (ev(e[2]) as number);
    case 'mul': return (ev(e[1]) as number) * (ev(e[2]) as number);
    case 'div': return (ev(e[1]) as number) / (ev(e[2]) as number);
    case 'mod': return (ev(e[1]) as number) % (ev(e[2]) as number);
    case 'neg': return -(ev(e[1]) as number);
    case 'floor': return Math.floor(ev(e[1]) as number);
    case 'lt': case 'le': {
      const a = ev(e[1]), b = ev(e[2]);
      if (typeof a === 'string') { const l = strLt(a, b as string); return e[0] === 'lt' ? l : l || a === b; }
      return e[0] === 'lt' ? (a as number) < (b as number) : (a as number) <= (b as number);
    }
    case 'eq': { const a = ev(e[1]), b = ev(e[2]); if (typeof a === 'number') return !Number.isNaN(a) && (a === b); return a === b; }
    case 'not': return !ev(e[1]);
    case 'and': { const a = ev(e[1]), b = ev(e[2]); return a ? b : false; }
    case 'or': { const a = ev(e[1]), b = ev(e[2]); return a ? true : b; }
    case 'if': return ev(e[1]) ? ev(e[2]) : ev(e[3]);
    case 'cat': return (ev(e[1]) as string) + (ev(e[2]) as string);
    case 'slen': return (ev(e[1]) as string).length;
    case 'slice': return sliceA(ev(e[1]) as string, ev(e[2]) as number, ev(e[3]) as number);
    case 'sindex': return indexA(ev(e[1]) as string, ev(e[2]) as string);
    case 'sat': { const s = ev(e[1]) as string, p = toInt(ev(e[2]) as number); return p < 0 || p >= s.length ? '' : String.fromCharCode(s.charCodeAt(p)); }
    case 'list': { const r: V[] = []; for (let i = 2; i < e.length; i++) r.push(ev(e[i])); return r; }
    case 'llen': return (ev(e[1]) as V[]).length;
    case 'lget': { const l = ev(e[1]) as V[], i = ev(e[2]) as number, d = ev(e[3]); return isInt(i) && i >= 0 && i < l.length ? l[i] : d; }
    case 'lcat': { const a = ev(e[1]) as V[], b = ev(e[2]) as V[]; const r: V[] = []; for (const x of a) r.push(x); for (const x of b) r.push(x); return r; }
    case 'map': { const l = ev(e[1]) as V[]; const r: V[] = []; for (const x of l) r.push(ev(e[3], { ...env, [e[2]]: x })); return r; }
    case 'filter': { const l = ev(e[1]) as V[]; const r: V[] = []; for (const x of l) if (ev(e[3], { ...env, [e[2]]: x })) r.push(x); return r; }
    case 'fold': { const l = ev(e[1]) as V[]; let acc = ev(e[2]); for (const x of l) acc = ev(e[5], { ...env, [e[3]]: acc, [e[4]]: x }); return acc; }
    case 'rec': { const o: any = {}; for (const [f, x] of e[1] as [string, E][]) o[f] = ev(x); return o; }
    case 'get': return (ev(e[1]) as any)[e[2]];
  }
  throw new Error('unknown idea ' + e[0]);
}

// ---------- evaluator B: print to JavaScript, run with node's own operators and String/Array methods ----------
function litJS(j: any): string {
  const v = fromJ(j);
  if (typeof v === 'number') return Number.isNaN(v) ? 'NaN' : v === Infinity ? 'Infinity' : v === -Infinity ? '(-Infinity)' : Object.is(v, -0) ? '(-0)' : v < 0 ? '(' + String(v) + ')' : String(v);
  return JSON.stringify(v);
}
export function toJS(e: E): string {
  const p = (x: E) => toJS(x);
  const nm = (s: string) => 'v_' + s;
  switch (e[0]) {
    case 'lit': return litJS(e[1]);
    case 'var': return nm(e[1]);
    case 'let': return `((${nm(e[1])}) => ${p(e[3])})(${p(e[2])})`;
    case 'add': return `(${p(e[1])} + ${p(e[2])})`;
    case 'sub': return `(${p(e[1])} - ${p(e[2])})`;
    case 'mul': return `(${p(e[1])} * ${p(e[2])})`;
    case 'div': return `(${p(e[1])} / ${p(e[2])})`;
    case 'mod': return `(${p(e[1])} % ${p(e[2])})`;
    case 'neg': return `(-${p(e[1])})`;
    case 'floor': return `Math.floor(${p(e[1])})`;
    case 'lt': return `(${p(e[1])} < ${p(e[2])})`;
    case 'le': return `(${p(e[1])} <= ${p(e[2])})`;
    case 'eq': return `(${p(e[1])} === ${p(e[2])})`;
    case 'not': return `(!${p(e[1])})`;
    case 'and': return `(${p(e[1])} && ${p(e[2])})`;
    case 'or': return `(${p(e[1])} || ${p(e[2])})`;
    case 'if': return `(${p(e[1])} ? ${p(e[2])} : ${p(e[3])})`;
    case 'cat': return `(${p(e[1])} + ${p(e[2])})`;
    case 'slen': return `${p(e[1])}.length`;
    case 'slice': return `${p(e[1])}.slice(${p(e[2])}, ${p(e[3])})`;
    case 'sindex': return `${p(e[1])}.indexOf(${p(e[2])})`;
    case 'sat': return `${p(e[1])}.charAt(${p(e[2])})`;
    case 'list': return `[${e.slice(2).map(p).join(', ')}]`;
    case 'llen': return `${p(e[1])}.length`;
    case 'lget': return `((l, i, d) => Number.isInteger(i) && i >= 0 && i < l.length ? l[i] : d)(${p(e[1])}, ${p(e[2])}, ${p(e[3])})`;
    case 'lcat': return `[...${p(e[1])}, ...${p(e[2])}]`;
    case 'map': return `${p(e[1])}.map((${nm(e[2])}) => ${p(e[3])})`;
    case 'filter': return `${p(e[1])}.filter((${nm(e[2])}) => ${p(e[3])})`;
    case 'fold': return `${p(e[1])}.reduce((${nm(e[3])}, ${nm(e[4])}) => ${p(e[5])}, ${p(e[2])})`;
    case 'rec': return `({${(e[1] as [string, E][]).map(([f, x]) => JSON.stringify(f) + ': ' + p(x)).join(', ')}})`;
    case 'get': return `${p(e[1])}[${JSON.stringify(e[2])}]`;
  }
  throw new Error('unknown idea ' + e[0]);
}
export function compileB(pr: Prog): (...a: V[]) => V {
  return new Function(...pr.params.map(([n]) => 'v_' + n), '"use strict"; return ' + toJS(pr.body) + ';') as any;
}
export const runA = (pr: Prog, args: V[]): V => { const env: Env = {}; pr.params.forEach(([n], i) => env[n] = args[i]); return evalA(pr.body, env); };

// ---------- seeded random ----------
export function rng(seed: number) {
  let s = seed >>> 0;
  const r = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  return { r, int: (n: number) => Math.floor(r() * n), pick: <X>(a: X[]): X => a[Math.floor(r() * a.length)] };
}
export type R = ReturnType<typeof rng>;

// ---------- random values (edge-heavy: -0, NaN, Infinity, big, halves, empty, surrogates) ----------
const SPECIAL = [0, -0, NaN, Infinity, -Infinity, 0.5, -1.5, 2.5, 1e16, -1e16, 9007199254740993, 0.1, 0.30000000000000004, 1e-300, 5e-324, 1.7976931348623157e308];
const CHUNKS = ['a', 'b', 'c', ' ', '-', 'A', 'é', '😀', '\ud800', '\udc00', '0', '1'];
export function randNum(R: R): number {
  const u = R.r();
  if (u < 0.55) return R.int(13) - 4;
  if (u < 0.8) return R.pick(SPECIAL);
  if (u < 0.9) return (R.int(41) - 20) / 2;
  return (R.r() - 0.5) * Math.pow(10, R.int(12) - 3);
}
export function randStr(R: R): string {
  const n = R.r() < 0.15 ? 0 : 1 + R.int(6); let s = '';
  for (let i = 0; i < n; i++) s += R.r() < 0.7 ? R.pick(CHUNKS.slice(0, 6)) : R.pick(CHUNKS);
  return s;
}
export function randVal(t: T, R: R): V {
  if (t === 'num') return randNum(R);
  if (t === 'bool') return R.r() < 0.5;
  if (t === 'str') return randStr(R);
  if ('list' in t) { const n = R.r() < 0.15 ? 0 : 1 + R.int(5); const a: V[] = []; for (let i = 0; i < n; i++) a.push(R.r() < 0.2 && a.length ? a[R.int(a.length)] : randVal(t.list, R)); return a; }
  const o: any = {}; for (const [f, u] of t.rec) o[f] = randVal(u, R); return o;
}

// ---------- signatures and random well-typed programs ----------
export const SIGS: [string, T][][] = [
  [['x', 'num']], [['x', 'num'], ['y', 'num']], [['s', 'str']], [['s', 'str'], ['t', 'str']], [['s', 'str'], ['n', 'num']],
  [['l', LN]], [['l', LN], ['n', 'num']], [['l', LS]], [['r', REC]], [['l', LR]], [['l', LN], ['s', 'str']],
];
export const RETS: T[] = ['num', 'bool', 'str', LN, LS, REC, LR];
export const NUMLIT = [0, 1, 2, 3, -1, 10, 0.5], STRLIT = ['', 'a', ' ', '-'];
export const litOf = (v: V): E => ['lit', toJ(v)];
export const BODYMAX = 3;   // lambda bodies are at most this many nodes (generator and builder agree)

type Ctx = [string, T][];
export function size(e: E): number {
  switch (e[0]) {
    case 'lit': case 'var': return 1;
    case 'list': return 1 + e.slice(2).reduce((s: number, x: E) => s + size(x), 0);
    case 'rec': return 1 + (e[1] as [string, E][]).reduce((s, [, x]) => s + size(x), 0);
    case 'get': return 1 + size(e[1]);
    case 'let': return 1 + size(e[2]) + size(e[3]);
    case 'map': case 'filter': return 1 + size(e[1]) + size(e[3]);
    case 'fold': return 1 + size(e[1]) + size(e[2]) + size(e[5]);
    default: return 1 + e.slice(1).reduce((s: number, x: E) => s + size(x), 0);
  }
}
let fresh = 0;
function split(R: R, n: number, k: number): number[] {   // n nodes into k parts, each >= 1
  const p = new Array(k).fill(1); for (let i = 0; i < n - k; i++) p[R.int(k)]++; return p;
}
// generate an expression of type t with about n nodes (n >= 1). ctx = variables in scope.
// gen = gen0 + "no dead parts": an inner part that reads no variable is constant and is re-drawn (up to 8 times);
// lambda bodies must read the lambda variable; list inputs of map/filter/fold/llen must read a variable.
const anyVar = (e: E): boolean => Array.isArray(e) && (e[0] === 'var' || (e[0] !== 'lit' && (e[0] === 'rec' ? (e[1] as any[]).some(p => anyVar(p[1])) : e.some(x => Array.isArray(x) && anyVar(x)))));
function deadFree(e: E): boolean {
  if (e[0] === 'map' || e[0] === 'filter') return anyVar(e[1]) && usesVar(e[3], e[2]);
  if (e[0] === 'fold') return anyVar(e[1]) && usesVar(e[5], e[4]);
  if (e[0] === 'llen' || e[0] === 'if' || e[0] === 'lget') return anyVar(e[1]);
  return true;
}
export function gen(t: T, n: number, ctx: Ctx, R: R, depth = 0): E {
  let e = gen0(t, n, ctx, R, depth);
  for (let k = 0; k < 8 && e[0] !== 'lit' && e[0] !== 'var' && !(e[0] === 'list' && e.length === 2) && (!anyVar(e) || !deadFree(e)); k++) e = gen0(t, n, ctx, R, depth);
  return e;
}
function gen0(t: T, n: number, ctx: Ctx, R: R, depth = 0): E {
  const vars = ctx.filter(([, u]) => teq(u, t));
  const leaf = (): E | null => {
    if (vars.length && (R.r() < 0.75 || (t !== 'num' && t !== 'str' && t !== 'bool'))) return ['var', R.pick(vars)[0]];
    if (t === 'num') return litOf(R.pick(NUMLIT));
    if (t === 'str') return litOf(R.pick(STRLIT));
    if (t === 'bool') return ['lit', R.r() < 0.5];
    if (typeof t === 'object' && 'list' in t) return ['list', t.list];
    return null;
  };
  if (n <= 1 || depth > 6) { const l = leaf(); if (l) return l; if (typeof t === 'object' && 'rec' in t) return ['rec', t.rec.map(([f, u]) => [f, gen(u, 1, ctx, R, depth + 1)])]; }
  const opts: (() => E)[] = [];
  const m = n - 1;
  const two = (a: T, b: T, k: string) => () => { const [x, y] = split(R, Math.max(m, 2), 2); return [k, gen(a, x, ctx, R, depth + 1), gen(b, y, ctx, R, depth + 1)]; };
  const one = (a: T, k: string) => () => [k, gen(a, Math.max(m, 1), ctx, R, depth + 1)];
  const anyList = (): T => R.pick([LN, LS, LR]);
  const lamName = () => 'x' + (fresh++ % 4) + '_' + depth;
  const bodyN = () => 1 + R.int(BODYMAX);
  const listVars = ctx.filter(([, u]) => typeof u === 'object' && 'list' in u);
  const pickList = (): T => listVars.length && R.r() < 0.8 ? R.pick(listVars)[1] : anyList();
  if (t === 'num') {
    for (const k of ['add', 'sub', 'mul', 'div', 'mod']) opts.push(two('num', 'num', k));
    opts.push(one('num', 'neg'), one('num', 'floor'), one('str', 'slen'), two('str', 'str', 'sindex'), () => ['llen', gen(pickList(), Math.max(m, 1), ctx, R, depth + 1)]);
    opts.push(() => { const [a, b, c] = split(R, Math.max(m, 3), 3); return ['lget', gen(LN, a, ctx, R, depth + 1), gen('num', b, ctx, R, depth + 1), gen('num', c, ctx, R, depth + 1)]; });
    opts.push(() => ['get', gen(REC, Math.max(m, 3), ctx, R, depth + 1), 'a']);
  }
  if (t === 'bool') {
    for (const k of ['lt', 'le', 'eq']) opts.push(() => { const u: T = R.r() < 0.65 ? 'num' : 'str'; return two(u, u, k)(); });
    opts.push(one('bool', 'not'), two('bool', 'bool', 'and'), two('bool', 'bool', 'or'));
  }
  if (t === 'str') {
    opts.push(two('str', 'str', 'cat'), () => { const [a, b, c] = split(R, Math.max(m, 3), 3); return ['slice', gen('str', a, ctx, R, depth + 1), gen('num', b, ctx, R, depth + 1), gen('num', c, ctx, R, depth + 1)]; });
    opts.push(two('str', 'num', 'sat'), () => { const [a, b, c] = split(R, Math.max(m, 3), 3); return ['lget', gen(LS, a, ctx, R, depth + 1), gen('num', b, ctx, R, depth + 1), gen('str', c, ctx, R, depth + 1)]; });
    opts.push(() => ['get', gen(REC, Math.max(m, 3), ctx, R, depth + 1), 'b']);
  }
  if (typeof t === 'object' && 'list' in t) {
    const el = t.list;
    opts.push(() => { const k = Math.min(2, Math.max(0, m)); const ps = k ? split(R, Math.max(m, k), k) : []; return ['list', el, ...ps.map(x => gen(el, x, ctx, R, depth + 1))]; });
    opts.push(two(t, t, 'lcat'));
    opts.push(() => { const src = pickList() as any; const b = bodyN(); const x = lamName(); return ['map', gen(src, Math.max(m - b, 1), ctx, R, depth + 1), x, gen(el, b, [...ctx, [x, src.list]], R, depth + 1)]; });
    opts.push(() => { const b = bodyN(); const x = lamName(); return ['filter', gen(t, Math.max(m - b, 1), ctx, R, depth + 1), x, gen('bool', b, [...ctx, [x, el]], R, depth + 1)]; });
  }
  if (typeof t === 'object' && 'rec' in t) {
    opts.push(() => { const ps = split(R, Math.max(m, t.rec.length), t.rec.length); return ['rec', t.rec.map(([f, u], i) => [f, gen(u, ps[i], ctx, R, depth + 1)])]; });
    opts.push(() => { const [a, b, c] = split(R, Math.max(m, 3), 3); return ['lget', gen(LR, a, ctx, R, depth + 1), gen('num', b, ctx, R, depth + 1), gen(REC, c, ctx, R, depth + 1)]; });
  }
  // shared by all types: if, fold, let
  opts.push(() => { const [a, b, c] = split(R, Math.max(m, 3), 3); return ['if', gen('bool', a, ctx, R, depth + 1), gen(t, b, ctx, R, depth + 1), gen(t, c, ctx, R, depth + 1)]; });
  if (t === 'num' || t === 'str' || t === 'bool') opts.push(() => {
    const src = pickList() as any; const b = bodyN(); const [a, c] = split(R, Math.max(m - b, 2), 2); const ac = 'a' + depth, x = lamName();
    return ['fold', gen(src, a, ctx, R, depth + 1), gen(t, c, ctx, R, depth + 1), ac, x, gen(t, b, [...ctx, [ac, t], [x, src.list]], R, depth + 1)];
  });
  if (n >= 4 && R.r() < 0.25) opts.push(() => { const u: T = R.pick(['num', 'str', t]); const [a, b] = split(R, m, 2); const v = 'v' + depth; return ['let', v, gen(u, a, ctx, R, depth + 1), gen(t, b, [...ctx, [v, u]], R, depth + 1)]; });
  return R.pick(opts)();
}
export function genProg(R: R, n: number, sig?: [string, T][], ret?: T): Prog {
  const params = sig ?? R.pick(SIGS); const rt = ret ?? R.pick(RETS);
  const body = gen(rt, n, params, R);
  typeOf(body, Object.fromEntries(params));
  return { params, ret: rt, body };
}
export const randArgs = (pr: Prog, R: R): V[] => pr.params.map(([, t]) => randVal(t, R));
export function usesVar(e: E, name: string): boolean {
  if (!Array.isArray(e)) return false;
  if (e[0] === 'var') return e[1] === name;
  if (e[0] === 'lit') return false;
  if (e[0] === 'rec') return (e[1] as [string, E][]).some(([, x]) => usesVar(x, name));
  return e.some(x => Array.isArray(x) && usesVar(x, name));
}
export const show = (e: E): string => {
  switch (e[0]) {
    case 'lit': return JSON.stringify(e[1]);
    case 'var': return e[1];
    case 'list': return '[' + e.slice(2).map(show).join(', ') + ']';
    case 'rec': return '{' + (e[1] as [string, E][]).map(([f, x]) => f + ': ' + show(x)).join(', ') + '}';
    case 'get': return show(e[1]) + '.' + e[2];
    case 'let': return `(let ${e[1]} = ${show(e[2])} in ${show(e[3])})`;
    case 'map': case 'filter': return `${e[0]}(${show(e[1])}, ${e[2]} => ${show(e[3])})`;
    case 'fold': return `fold(${show(e[1])}, ${show(e[2])}, (${e[3]}, ${e[4]}) => ${show(e[5])})`;
    default: return e[0] + '(' + e.slice(1).map(show).join(', ') + ')';
  }
};
/* FORMAT
 program  = {"params": [[name, type], ...], "ret": type, "body": expr}
 type     = "num" | "bool" | "str" | {"list": type} | {"rec": [[field, type], ...]}
 expr     = ["lit", v] (num/bool/str only) | ["var", name] | ["let", name, e, body]
          | [op, e...] for add sub mul div mod neg floor lt le eq not and or if cat slen slice sindex sat llen lget lcat
          | ["list", elemType, e...] | ["map", l, x, body] | ["filter", l, x, body] | ["fold", l, init, acc, x, body]
          | ["rec", [[field, e], ...]] | ["get", r, field]
 value    = JSON number (finite, not -0) | {"$num": "NaN"|"Infinity"|"-Infinity"|"-0"} | true/false | JSON string (UTF-16, lone surrogates as \\uD800)
          | [value...] | {"$rec": {field: value}}
*/
