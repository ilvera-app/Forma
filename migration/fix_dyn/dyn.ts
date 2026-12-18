// fix_dyn/dyn.ts: dynamic-type core (union values, typeof/null tests, a?.b, ??, throw, try, JSON.parse),
// evaluator A (interpreter), evaluator B (print JS + run), outcome-aware builder with split-by-type + decision lists.
export type V = number | string | boolean | null | undefined | V[] | { [k: string]: V };
export const TAGS = ['null', 'undef', 'bool', 'num', 'str', 'list', 'rec'];
export const tag = (v: V): string => v === null ? 'null' : v === undefined ? 'undef' : typeof v === 'boolean' ? 'bool' : typeof v === 'number' ? 'num' : typeof v === 'string' ? 'str' : Array.isArray(v) ? 'list' : 'rec';
export function ser(v: V): string {
  if (v === undefined) return 'U'; if (v === null) return 'N';
  if (typeof v === 'number') return Object.is(v, -0) ? '-0' : 'n' + String(v);
  if (typeof v === 'boolean') return v ? 'T' : 'F';
  if (typeof v === 'string') return JSON.stringify(v);
  if (Array.isArray(v)) return '[' + v.map(ser).join(',') + ']';
  return '{' + Object.keys(v).sort().map(k => k + ':' + ser((v as any)[k])).join(',') + '}';
}
// ---- outcome: ok value | throw "Name: message" | INV (op not defined for these types: never a behaviour) ----
export type Cell = { k: 0; v: V } | { k: 1; e: string } | { k: 2 };
const INV: Cell = { k: 2 };
const ok = (v: V): Cell => ({ k: 0, v });
export const ckey = (c: Cell) => c.k === 0 ? 'o' + ser(c.v) : c.k === 1 ? 't' + c.e : 'I';
class Thr { e: string; constructor(e: string) { this.e = e; } }
class Inv { }
const isn = (x: V) => typeof x === 'number', iss = (x: V) => typeof x === 'string';
const isNil = (x: V) => x === null || x === undefined;
const isRec = (x: V) => typeof x === 'object' && x !== null && !Array.isArray(x);
const isTag = (t: string, x: V) => tag(x) === t;
const optGet = (r: V, f: string): V => (r as any)?.[f];
export type E = any[];
const dec = (x: any) => x === 'NaN$' ? NaN : x === 'Inf$' ? Infinity : x === '-Inf$' ? -Infinity : x === '-0$' ? -0 : x === 'U$' ? undefined : x;
// A: direct interpreter. env maps names to values. Throws Thr (a JS error as behaviour) or Inv.
export function evalA(e: E, env: { [n: string]: V }): V {
  const ev = (x: E) => evalA(x, env);
  switch (e[0]) {
    case 'lit': return dec(e[1]);
    case 'var': return env[e[1]];
    case 'throw': throw new Thr(e[1]);
    case 'if': { const c = ev(e[1]); if (typeof c !== 'boolean') throw new Inv(); return c ? ev(e[2]) : ev(e[3]); }
    case 'try': { try { return ev(e[1]); } catch (x) { if (x instanceof Thr) return ev(e[2]); throw x; } }
    case 'coal': { const a = ev(e[1]); return isNil(a) ? ev(e[2]) : a; }
    case 'is': return isTag(e[1], ev(e[2]));
    case 'isnil': return isNil(ev(e[1]));
    case 'get': return optGet(ev(e[1]), e[2]);
    case 'at': { const r = ev(e[1]), i = ev(e[2]); if (!isn(i) || !(isNil(r) || iss(r) || Array.isArray(r))) throw new Inv(); return (r as any)?.[i as number]; }
    case 'jparse': { const s = ev(e[1]); if (!iss(s)) throw new Inv(); try { return JSON.parse(s as string); } catch (x: any) { throw new Thr(x.name + ': ' + x.message); } }
    case 'list1': return [ev(e[1])];
    case 'not': { const a = ev(e[1]); if (typeof a !== 'boolean') throw new Inv(); return !a; }
    case 'neg': case 'floor': { const a = ev(e[1]); if (!isn(a)) throw new Inv(); return e[0] === 'neg' ? -(a as number) : Math.floor(a as number); }
    case 'slen': { const a = ev(e[1]); if (!iss(a)) throw new Inv(); return (a as string).length; }
    case 'llen': { const a = ev(e[1]); if (!Array.isArray(a)) throw new Inv(); return a.length; }
    case 'sum': { const a = ev(e[1]); if (!Array.isArray(a) || !a.every(isn)) throw new Inv(); let s = 0; for (const x of a as number[]) s += x; return s; }
    case 'eq': { const a = ev(e[1]), b = ev(e[2]); if ((typeof a === 'object' && a !== null) || (typeof b === 'object' && b !== null)) throw new Inv(); return a === b; }
    case 'lt': case 'le': { const a = ev(e[1]), b = ev(e[2]); if (!((isn(a) && isn(b)) || (iss(a) && iss(b)))) throw new Inv(); return e[0] === 'lt' ? (a as any) < (b as any) : (a as any) <= (b as any); }
    case 'cat': { const a = ev(e[1]), b = ev(e[2]); if (!iss(a) || !iss(b)) throw new Inv(); return (a as string) + (b as string); }
    case 'add': case 'sub': case 'mul': case 'div': case 'mod': {
      const a = ev(e[1]), b = ev(e[2]); if (!isn(a) || !isn(b)) throw new Inv(); const x = a as number, y = b as number;
      return e[0] === 'add' ? x + y : e[0] === 'sub' ? x - y : e[0] === 'mul' ? x * y : e[0] === 'div' ? x / y : x % y;
    }
    case 'slice': { const s = ev(e[1]), i = ev(e[2]), j = ev(e[3]); if (!iss(s) || !isn(i) || !isn(j)) throw new Inv(); return (s as string).slice(i as number, j as number); }
  }
  throw new Error('bad op ' + e[0]);
}
export function runA(e: E, env: { [n: string]: V }): Cell {
  try { return ok(evalA(e, env)); } catch (x) { if (x instanceof Thr) return { k: 1, e: x.e }; if (x instanceof Inv) return INV; throw x; }
}
// B: print JavaScript text
const jl = (v: any): string => v === 'NaN$' ? 'NaN' : v === 'Inf$' ? 'Infinity' : v === '-Inf$' ? '-Infinity' : v === '-0$' ? '-0' : v === 'U$' ? 'undefined' : (JSON.stringify(v) ?? 'undefined');
export function toJS(e: E): string {
  const p = toJS;
  switch (e[0]) {
    case 'lit': return '(' + jl(e[1]) + ')';
    case 'var': return 'v_' + e[1];
    case 'throw': { const i = e[1].indexOf(': '); return `(() => { throw new ${e[1].slice(0, i)}(${JSON.stringify(e[1].slice(i + 2))}); })()`; }
    case 'if': return `(${p(e[1])} ? ${p(e[2])} : ${p(e[3])})`;
    case 'try': return `(() => { try { return ${p(e[1])}; } catch (e) { return ${p(e[2])}; } })()`;
    case 'coal': return `(${p(e[1])} ?? ${p(e[2])})`;
    case 'is': { const a = p(e[2]); return e[1] === 'null' ? `(${a} === null)` : e[1] === 'undef' ? `(${a} === undefined)` : e[1] === 'bool' ? `(typeof ${a} === 'boolean')` : e[1] === 'num' ? `(typeof ${a} === 'number')` : e[1] === 'str' ? `(typeof ${a} === 'string')` : e[1] === 'list' ? `Array.isArray(${a})` : `((x) => typeof x === 'object' && x !== null && !Array.isArray(x))(${a})`; }
    case 'isnil': return `(${p(e[1])} == null)`;
    case 'get': return `((${p(e[1])})?.${e[2]})`;
    case 'at': return `((${p(e[1])})?.[${p(e[2])}])`;
    case 'jparse': return `JSON.parse(${p(e[1])})`;
    case 'list1': return `[${p(e[1])}]`;
    case 'not': return `(!${p(e[1])})`;
    case 'neg': return `(-${p(e[1])})`;
    case 'floor': return `Math.floor(${p(e[1])})`;
    case 'slen': case 'llen': return `${p(e[1])}.length`;
    case 'sum': return `${p(e[1])}.reduce((a, b) => a + b, 0)`;
    case 'eq': return `(${p(e[1])} === ${p(e[2])})`;
    case 'lt': return `(${p(e[1])} < ${p(e[2])})`;
    case 'le': return `(${p(e[1])} <= ${p(e[2])})`;
    case 'cat': case 'add': return `(${p(e[1])} + ${p(e[2])})`;
    case 'sub': return `(${p(e[1])} - ${p(e[2])})`;
    case 'mul': return `(${p(e[1])} * ${p(e[2])})`;
    case 'div': return `(${p(e[1])} / ${p(e[2])})`;
    case 'mod': return `(${p(e[1])} % ${p(e[2])})`;
    case 'slice': return `${p(e[1])}.slice(${p(e[2])}, ${p(e[3])})`;
  }
  throw new Error('bad op');
}
export function lits(e: E, out: V[] = []): V[] { if (e[0] === 'lit') out.push(dec(e[1])); else for (let i = 1; i < e.length; i++) if (Array.isArray(e[i]) && typeof e[i][0] === 'string') lits(e[i], out); return out; }

// ---- the builder ----
export type Row = { inp: V[]; out: Cell };
const enc = (v: V): any => v === undefined ? 'U$' : (typeof v === 'number' && !Number.isFinite(v)) ? (Number.isNaN(v) ? 'NaN$' : v > 0 ? 'Inf$' : '-Inf$') : Object.is(v, -0) ? '-0$' : v;
const isLitable = (v: V) => v === undefined || v === null || typeof v !== 'object';
type Term = { e: E; sz: number; cells: Cell[]; keys: string[] };
export type SubResult = { ok: true; e: E } | { ok: false; why: string };
export function solveSub(rows: Row[], pnames: string[], maxSize = 6, poolCap = 7000): SubResult {
  const tkeys = rows.map(r => ckey(r.out));
  const pool: Term[] = []; const seen = new Set<string>(); const bySize: Term[][] = [[], [], [], [], [], [], [], [], []];
  const add = (e: E, cells: Cell[], sz: number): Term | null => {
    if (cells.every(c => c.k === 2)) return null;
    const keys = cells.map(ckey); const k = keys.join('|'); if (seen.has(k)) return null; seen.add(k);
    const t = { e, sz, cells, keys }; pool.push(t); bySize[sz].push(t); return t;
  };
  const mk = (e: E): Cell[] => rows.map(r => { const env: any = {}; pnames.forEach((p, i) => env[p] = r.inp[i]); return runA(e, env); });
  const consts = new Map<string, V>(); const addc = (v: V) => { if (isLitable(v) || (Array.isArray(v) && v.length === 0)) consts.set(ser(v), v); };
  [0, 1, 2, -1, '', null, undefined, true, false, []].forEach(addc);
  const throws = new Set<string>(); let mined = 0;
  for (const r of rows) {
    if (r.out.k === 1) throws.add(r.out.e);
    else if (r.out.k === 0) {
      const o = r.out.v; if (isLitable(o) && mined < 14 && !consts.has(ser(o))) { addc(o); mined++; }
      if (typeof o === 'string') for (const v of r.inp) if (typeof v === 'string' && v.length > 0) { if (o.startsWith(v) && o.length > v.length) addc(o.slice(v.length)); if (o.endsWith(v) && o.length > v.length) addc(o.slice(0, o.length - v.length)); }
    }
  }
  const shape = (c: Cell) => c.k === 1 ? 't' + c.e : c.k === 0 ? 'o' + tag(c.v) + (tag(c.v) === 'num' || tag(c.v) === 'list' || tag(c.v) === 'rec' ? '' : ser(c.v)) : 'I';
  for (let pi = 0; pi < pnames.length; pi++) for (const feat of [(v: V) => typeof v === 'number' ? v : undefined, (v: V) => (typeof v === 'string' || Array.isArray(v)) ? v.length : undefined]) {
    const col = rows.map(r => [feat(r.inp[pi]), shape(r.out)] as [number | undefined, string]).filter(x => x[0] !== undefined && !Number.isNaN(x[0])).sort((a, b) => (a[0] as number) - (b[0] as number));
    let cnt = 0; for (let i = 1; i < col.length && cnt < 8; i++) if (col[i][1] !== col[i - 1][1]) { addc(col[i][0] as number); addc(col[i - 1][0] as number); cnt++; }
  }
  const fields = new Set<string>(['length']); for (const r of rows) for (const v of r.inp) if (isRec(v)) Object.keys(v as any).forEach(k => fields.add(k));
  const targetEq = (t: Term) => t.keys.every((k, i) => k === tkeys[i]);
  let found: Term | null = null; const check = (t: Term | null) => { if (t && !found && targetEq(t)) found = t; };
  pnames.forEach(p => check(add(['var', p], mk(['var', p]), 1)));
  for (const v of consts.values()) check(add(['lit', enc(v)], mk(['lit', enc(v)]), 1));
  for (const e of throws) check(add(['throw', e], mk(['throw', e]), 1));
  if (found) return { ok: true, e: (found as Term).e };
  const un = ['not', 'neg', 'floor', 'slen', 'llen', 'sum', 'isnil', 'jparse', 'list1'];
  const bin = ['add', 'sub', 'mul', 'div', 'mod', 'lt', 'le', 'eq', 'cat', 'coal', 'at', 'try'];
  for (let sz = 2; sz <= maxSize && !found && pool.length < poolCap; sz++) {
    for (const t of bySize[sz - 1].slice()) {
      for (const o of un) { const e = [o, t.e]; check(add(e, mk(e), sz)); }
      for (const g of TAGS) { const e = ['is', g, t.e]; check(add(e, mk(e), sz)); }
      for (const f of fields) { const e = ['get', t.e, f]; check(add(e, mk(e), sz)); }
    }
    for (let a = 1; a <= sz - 2; a++) {
      const b = sz - 1 - a; if (b < 1) continue;
      for (const ta of bySize[a].slice()) for (const tb of bySize[b].slice()) for (const o of bin) { if (pool.length > poolCap) break; const e = [o, ta.e, tb.e]; check(add(e, mk(e), sz)); }
    }
    if (sz === 4) for (const ta of bySize[1].slice()) for (const tb of bySize[1].slice()) for (const tc of bySize[1].slice()) { const e = ['slice', ta.e, tb.e, tc.e]; check(add(e, mk(e), 4)); }
    if (found) return { ok: true, e: (found as Term).e };
  }
  const conds = pool.filter(t => t.cells.every(c => c.k === 0 && typeof (c as any).v === 'boolean'));
  const matchAll = (rowsIdx: number[]): Term | null => { let best: Term | null = null; for (const t of pool) { let good = true; for (const i of rowsIdx) if (t.keys[i] !== tkeys[i]) { good = false; break; } if (good && (!best || t.sz < best.sz)) best = t; } return best; };
  const buildDL = (R: number[], depth: number): E | null => {
    const d = matchAll(R); if (d) return d.e; if (depth === 0) return null;
    let bestC: { c: Term; a: Term; S: number[] } | null = null;
    for (const c of conds) {
      const S = R.filter(i => (c.cells[i] as any).v === true); if (S.length === 0 || S.length === R.length) continue;
      if (bestC && S.length < bestC.S.length) continue;
      const a = matchAll(S); if (!a) continue;
      if (!bestC || S.length > bestC.S.length || (S.length === bestC.S.length && c.sz + a.sz < bestC.c.sz + bestC.a.sz)) bestC = { c, a, S };
    }
    if (!bestC) return null;
    const Rest = R.filter(i => !bestC!.S.includes(i)); const rest = buildDL(Rest, depth - 1); if (!rest) return null;
    return ['if', bestC.c.e, bestC.a.e, rest];
  };
  const r = buildDL(rows.map((_, i) => i), 4);
  if (r) return { ok: true, e: r };
  return { ok: false, why: 'no term/decision list within size ' + maxSize + ' (pool ' + pool.length + ')' };
}
export type Prog = { pnames: string[]; subs: { tags: string[]; e: E }[] };
export function progToJS(p: Prog, name = 'rb'): string {
  const test = (tags: string[]) => tags.map((t, i) => toJS(['is', t, ['var', p.pnames[i]]])).join(' && ');
  let body = '';
  p.subs.forEach((s, i) => { body += (i === p.subs.length - 1 ? '' : `if (${test(s.tags)}) `) + `return ${toJS(s.e)};\n  `; });
  return `function ${name}(${p.pnames.map(n => 'v_' + n).join(', ')}) {\n  ${body}}`;
}
export function runProgA(p: Prog, inp: V[]): Cell {
  const tg = inp.map(tag); const s = p.subs.find(s => s.tags.every((t, i) => t === tg[i])) ?? p.subs[p.subs.length - 1];
  const env: any = {}; p.pnames.forEach((n, i) => env[n] = inp[i]); return runA(s.e, env);
}
export function build(rows: Row[], pnames: string[]): { prog?: Prog; fails: { tags: string[]; why: string }[] } {
  const groups = new Map<string, Row[]>();
  for (const r of rows) { const k = r.inp.map(tag).join(','); if (!groups.has(k)) groups.set(k, []); groups.get(k)!.push(r); }
  const subs: Prog['subs'] = []; const fails: { tags: string[]; why: string }[] = [];
  for (const [k, g] of groups) {
    const res = solveSub(g, pnames);
    if (res.ok) subs.push({ tags: k.split(','), e: res.e }); else fails.push({ tags: k.split(','), why: res.why });
  }
  if (fails.length) return { fails };
  subs.sort((a, b) => groups.get(a.tags.join(','))!.length - groups.get(b.tags.join(','))!.length);
  return { prog: { pnames, subs }, fails };
}
