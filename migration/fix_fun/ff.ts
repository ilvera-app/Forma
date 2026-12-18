// fix_fun: core set + function-typed inputs (probes = recording stubs) and function-typed outputs (probe table).
// F-extension ideas added to core1 (core.ts copied, not edited):
//   ["call", f, a...]  call a function value          ["lam", [[y,T]...], body]  closure (captures env)
//   ["any"|"all", l, x, body]  short-circuit            ["find", l, x, body, default]  first x with body true, else default (evaluated after the loop)
//   ["firstidx", n, i, body]  first i in 0..cnt(n)-1 with body true, else -1 (cnt = NaN->0, trunc, clamp 0..64)
//   ["seq", a, b]  evaluate a (value dropped), then b.   if / and / or are LAZY (only the needed side runs; core1 runs both, same for pure code).
// Types: 'num'|'bool'|'str'|{list}|{fn:[argTypes], ret}.   Behaviour of a program = (result, ordered call trace of every function-typed input).
// Function-typed OUTPUT: behaviour = for each probe argument tuple, the result, with the stub events that call produced (marker events '#').
import { evalA as evalCore, toJS as toJSCore, same, ser, fromJ, rng } from './core.ts';
export { same, ser, rng };
export type E = any[]; export type V = any;
export type FnT = { fn: string[]; ret: string };            // arg/ret types are 'num'|'bool'|'str'
export type Ty = string;                                       // builder types: num bool str LN LS
export type PT = string | { list: string } | FnT;
export type Prog = { name: string; params: [string, PT][]; ret: PT; body?: E; raw?: string; probeTypes?: string[] };
export type Ev = [string, V[], V | null];
export const isFn = (t: PT): t is FnT => typeof t === 'object' && 'fn' in t;
export const evSer = (t: Ev[]) => t.map(e => e[0] + '(' + e[1].map(ser).join(',') + ')=' + (e[2] === null || e[2] === undefined ? '_' : ser(e[2]))).join(' ; ');
const cntN = (x: number) => Number.isNaN(x) ? 0 : Math.min(64, Math.max(0, Math.trunc(x)));
// ---------- evaluator A: interpreter ----------
export function evalF(e: E, env: any): V {
  const ev = (x: E, en = env) => evalF(x, en);
  switch (e[0]) {
    case 'lit': return fromJ(e[1]);
    case 'var': return env[e[1]];
    case 'let': return ev(e[3], { ...env, [e[1]]: ev(e[2]) });
    case 'if': return ev(e[1]) ? ev(e[2]) : ev(e[3]);
    case 'and': return ev(e[1]) ? ev(e[2]) : false;
    case 'or': return ev(e[1]) ? true : ev(e[2]);
    case 'list': { const r: V[] = []; for (let i = 2; i < e.length; i++) r.push(ev(e[i])); return r; }
    case 'map': { const l = ev(e[1]); const r: V[] = []; for (const x of l) r.push(ev(e[3], { ...env, [e[2]]: x })); return r; }
    case 'filter': { const l = ev(e[1]); const r: V[] = []; for (const x of l) if (ev(e[3], { ...env, [e[2]]: x })) r.push(x); return r; }
    case 'fold': { const l = ev(e[1]); let acc = ev(e[2]); for (const x of l) acc = ev(e[5], { ...env, [e[3]]: acc, [e[4]]: x }); return acc; }
    case 'any': { const l = ev(e[1]); for (const x of l) if (ev(e[3], { ...env, [e[2]]: x })) return true; return false; }
    case 'all': { const l = ev(e[1]); for (const x of l) if (!ev(e[3], { ...env, [e[2]]: x })) return false; return true; }
    case 'find': { const l = ev(e[1]); for (const x of l) if (ev(e[3], { ...env, [e[2]]: x })) return x; return ev(e[4]); }
    case 'firstidx': { const n = cntN(ev(e[1])); for (let i = 0; i < n; i++) if (ev(e[3], { ...env, [e[2]]: i })) return i; return -1; }
    case 'seq': ev(e[1]); return ev(e[2]);
    case 'call': { const f = ev(e[1]); const a = e.slice(2).map((x: E) => ev(x)); return f(...a); }
    case 'lam': return (...a: V[]) => { const en = { ...env }; e[1].forEach(([n]: any, i: number) => en[n] = a[i]); return ev(e[2], en); };
    default: { const vals = e.slice(1).map((x: E) => ev(x)); const en: any = {}; vals.forEach((v: V, i: number) => en['__' + i] = v); return evalCore([e[0], ...vals.map((_: V, i: number) => ['var', '__' + i])], en); }
  }
}
// ---------- evaluator B: print JavaScript, run with node (real closures) ----------
const nm = (s: string) => 'v_' + s;
export function toJSF(e: E): string {
  const p = toJSF;
  switch (e[0]) {
    case 'lit': return toJSCore(['lit', e[1]]);
    case 'var': return nm(e[1]);
    case 'let': return `((${nm(e[1])}) => ${p(e[3])})(${p(e[2])})`;
    case 'list': return `[${e.slice(2).map(p).join(', ')}]`;
    case 'map': return `${p(e[1])}.map((${nm(e[2])}) => ${p(e[3])})`;
    case 'filter': return `${p(e[1])}.filter((${nm(e[2])}) => ${p(e[3])})`;
    case 'fold': return `${p(e[1])}.reduce((${nm(e[3])}, ${nm(e[4])}) => ${p(e[5])}, ${p(e[2])})`;
    case 'any': return `${p(e[1])}.some((${nm(e[2])}) => ${p(e[3])})`;
    case 'all': return `${p(e[1])}.every((${nm(e[2])}) => ${p(e[3])})`;
    case 'find': return `((L) => { for (const ${nm(e[2])} of L) { if (${p(e[3])}) return ${nm(e[2])}; } return ${p(e[4])}; })(${p(e[1])})`;
    case 'firstidx': return `((N) => { const n = __cnt(N); for (let ${nm(e[2])} = 0; ${nm(e[2])} < n; ${nm(e[2])}++) { if (${p(e[3])}) return ${nm(e[2])}; } return -1; })(${p(e[1])})`;
    case 'seq': return `(${p(e[1])}, ${p(e[2])})`;
    case 'call': return `${p(e[1])}(${e.slice(2).map(p).join(', ')})`;
    case 'lam': return `((${e[1].map(([n]: any) => nm(n)).join(', ')}) => ${p(e[2])})`;
    default: { const tpl = toJSCore([e[0], ...e.slice(1).map((_: E, i: number) => ['var', '__' + i])]); return tpl.replace(/v___(\d+)/g, (_, d) => '(' + p(e[1 + Number(d)]) + ')'); }
  }
}
export function compileF(params: [string, PT][], body: E): (...a: V[]) => V {
  const f = new Function('__cnt', ...params.map(([n]) => nm(n)), '"use strict"; return ' + toJSF(body) + ';') as any;
  return (...a: V[]) => f(cntN, ...a);
}
// ---------- stubs: function-typed input = probe the reader controls ----------
export type StubSpec = { kind: 'table'; seed: number; over: { [k: string]: V } } | { kind: 'queue'; ans: V[] } | { kind: 'const'; v: V }
  | { kind: 'aff'; a: number; b: number; over: { [k: string]: V } } | { kind: 'thr'; t: number; over: { [k: string]: V } };
export function hash32(s: string, seed: number): number { let h = (2166136261 ^ seed) >>> 0; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619) >>> 0; } h ^= h >>> 15; h = Math.imul(h, 2246822519) >>> 0; h ^= h >>> 13; return h >>> 0; }
export const NUMANS = [0, 1, 2, 3, -1, 10, 0.5, 5, -2, 100], STRANS = ['', 'a', 'ok', ' ', 'bc', '-', 'abc'];
const dflt = (t: string): V => t === 'num' ? 0 : t === 'bool' ? false : '';
export function mkStub(name: string, spec: StubSpec, ft: FnT, trace: Ev[]): (...a: V[]) => V {
  let k = 0;
  return (...args: V[]) => {
    let ans: V;
    const key = ser(args);
    if (spec.kind === 'queue') { ans = k < spec.ans.length ? spec.ans[k] : dflt(ft.ret); k++; }
    else if (spec.kind === 'const') ans = spec.v;
    else if (key in spec.over) ans = spec.over[key];
    else if (spec.kind === 'aff') { const x = args[0]; ans = typeof x === 'number' ? x * spec.a + spec.b : 0; }
    else if (spec.kind === 'thr') { const x = args[0]; ans = typeof x === 'number' ? x < spec.t : typeof x === 'string' ? x.length < spec.t : false; }
    else { const h = hash32(key, spec.seed); ans = ft.ret === 'num' ? NUMANS[h % NUMANS.length] : ft.ret === 'bool' ? (h & 1) === 1 : STRANS[h % STRANS.length]; }
    trace.push([name, args, ans]); return ans;
  };
}
const ansOf = (R: ReturnType<typeof rng>, t: string): V => t === 'num' ? R.pick(NUMANS) : t === 'bool' ? R.r() < 0.5 : R.pick(STRANS);
export function randStub(ft: FnT, R: ReturnType<typeof rng>, inputs: V[] = []): StubSpec {
  const u = R.r();
  const over: any = {}; if (R.r() < 0.4 && ft.fn.length === 1) for (const x of inputs) if (R.r() < 0.5) over[ser([x])] = ansOf(R, ft.ret);
  if (ft.fn.length === 0 || u < 0.2) return { kind: 'queue', ans: Array.from({ length: 8 }, () => ansOf(R, ft.ret)) };
  if (ft.ret === 'num' && ft.fn[0] === 'num' && u < 0.55) return { kind: 'aff', a: R.pick([1, -1, 2, 0.5, 3]), b: R.pick([0, 1, -3, 2]), over };
  if (ft.ret === 'bool' && u < 0.55) return { kind: 'thr', t: R.pick([0, 1, 2, 3, -1, 5]), over };
  if (u < 0.65) return { kind: 'const', v: ansOf(R, ft.ret) };
  return { kind: 'table', seed: R.int(1 << 20), over };
}
// ---------- behaviour of a program on one row ----------
export type Row = { inp: V[]; probes?: V[][] };   // inp: values, or a StubSpec at function-typed params
export type Obs = { res: V; ev: Ev[] };
export function setup(params: [string, PT][], inp: V[], trace: Ev[]): V[] { return params.map(([n, t], i) => isFn(t) ? mkStub(n, inp[i], t, trace) : inp[i]); }
export function observe(params: [string, PT][], retT: PT, fn: (...a: V[]) => V, row: Row): Obs {
  const trace: Ev[] = []; const args = setup(params, row.inp, trace);
  let r: V; try { r = fn(...args); } catch (e) { return { res: { err: String(e) }, ev: trace }; }
  if (!isFn(retT)) return { res: r, ev: trace };
  const outs: V[] = []; (row.probes ?? []).forEach((pr, i) => { trace.push(['#', [i], null]); try { outs.push(r(...pr)); } catch (e) { outs.push({ err: String(e) }); } });
  return { res: outs, ev: trace };
}
export const obsKey = (o: Obs) => ser(o.res) + '#' + evSer(o.ev);
export const sameObs = (a: Obs, b: Obs) => same(a.res, b.res) && evSer(a.ev) === evSer(b.ev);
export function oracleOf(p: Prog): (row: Row) => Obs {   // the ORIGINAL program, run as real JavaScript. The builder only ever sees outputs.
  const fn = p.raw ? (new Function('__cnt', ...p.params.map(([n]) => nm(n)), '"use strict"; ' + p.raw) as any) : compileF(p.params, p.body!);
  const f = p.raw ? (...a: V[]) => fn(cntN, ...a) : fn;
  return (row) => observe(p.params, p.ret, f, row);
}
export function interpOf(params: [string, PT][], ret: PT, body: E): (row: Row) => Obs {   // evaluator A on a built program
  const f = (...a: V[]) => { const env: any = {}; params.forEach(([n], i) => env[n] = a[i]); return evalF(body, env); };
  return (row) => observe(params, ret, f, row);
}
