// Q1 EDGE INPUTS (builder side). Uses only: parameter types + the number/string CONSTANTS of the old program
// (READ has the old code; constants are used only to choose questions, never copied into the build).
import { rng, randVal, ser } from '../core1/core.ts';
import type { Prog, V, T, E } from '../core1/core.ts';
import { fromJ } from '../core1/core.ts';

const buf = new DataView(new ArrayBuffer(8));
function nextUp(x: number): number {           // next double up, by bit pattern
  if (Number.isNaN(x) || x === Infinity) return x;
  if (x === 0) return Number.MIN_VALUE;
  buf.setFloat64(0, x); let b = buf.getBigUint64(0);
  b = x > 0 ? b + 1n : b - 1n; buf.setBigUint64(0, b); return buf.getFloat64(0);
}
const nextDown = (x: number) => -nextUp(-x);

export function constants(e: E, nums: Set<number>, strs: Set<string>) {
  if (!Array.isArray(e)) return;
  if (e[0] === 'lit') { const v = fromJ(e[1]); if (typeof v === 'number') nums.add(v); else if (typeof v === 'string') strs.add(v); return; }
  for (const x of e) if (Array.isArray(x)) constants(x, nums, strs);
}

const uniq = (a: V[]): V[] => { const s = new Set<string>(); return a.filter(v => { const k = ser(v); if (s.has(k)) return false; s.add(k); return true; }); };

export function numEdges(consts: number[]): number[] {
  const base = [NaN, Infinity, -Infinity, -0, 0, 1, -1, 0.5, -0.5, 1.5, -1.5, 2, 2.5, 3, 4, 1e300, -1e300, 1e-300, Number.MIN_VALUE, -Number.MIN_VALUE,
    Number.MAX_VALUE, -Number.MAX_VALUE, 2 ** 53, 2 ** 53 + 2, -(2 ** 53), 0.1, 0.30000000000000004, 1e16, 2 ** 31, 2 ** 32, 1 / 3];
  const out: number[] = [...base];
  for (const c of consts) {
    if (!Number.isFinite(c)) continue;
    out.push(c, -c, c - 1, c + 1, c - 0.5, c + 0.5, nextUp(c), nextDown(c), c * 2, c / 2);
  }
  return uniq(out) as number[];
}
export function strEdges(consts: string[]): string[] {
  const base = ['', 'a', 'b', ' ', '-', 'A', 'é', '😀', '\ud800', '\udc00', '\ud800a', 'a\udc00', '0', '1', 'ab', 'ba', 'aa', 'a ', ' a', 'a-', 'abc', '😀a', 'a😀', 'aaaa'];
  const out: string[] = [...base];
  for (const c of consts) {
    out.push(c, c + c, c + 'a', 'a' + c, c + ' ', c.slice(0, -1), c.slice(1), 'b' + c + 'b');
    if (c.length) { const k = c.charCodeAt(c.length - 1); out.push(c.slice(0, -1) + String.fromCharCode(k + 1), c.slice(0, -1) + String.fromCharCode(Math.max(0, k - 1))); }
  }
  return uniq(out) as string[];
}
// LENGTHS NEAR CONSTANTS: for every small whole-number constant c (0..64) of the program, strings and lists of length c-1, c, c+1
function lensNear(N: number[]): number[] { const out = new Set<number>(); for (const c of N.slice(31)) if (Number.isInteger(c) && c >= 0 && c <= 64) for (const n of [c - 1, c, c + 1]) if (n >= 0) out.add(n); return [...out]; }
// values of one type: small "core" list (used in products) + full list (used alone)
function edgesOf(t: T, N: number[], S: string[]): { core: V[]; full: V[] } {
  const LENS = lensNear(N);
  if (t === 'num') return { core: N.slice(0, 12).concat(N.slice(31, 41)), full: N };
  if (t === 'str') { const ext = LENS.flatMap(n => ['a'.repeat(n), 'ab'.repeat(n).slice(0, n), '😀'.repeat(n).slice(0, n)]); return { core: S.slice(0, 10).concat(S.slice(24, 32)), full: uniq([...S, ...ext]) as string[] }; }
  if (t === 'bool') return { core: [true, false], full: [true, false] };
  if ('list' in t) {
    const el = edgesOf(t.list, N, S);
    const full: V[] = [[]];
    for (const v of el.full) full.push([v]);
    const c = el.core.slice(0, 8);
    for (const a of c) for (const b of c) full.push([a, b]);
    for (const v of el.full) full.push([v, v], [el.full[5 % el.full.length], v]);
    full.push(c.slice(0, 3), c.slice(0, 5), [c[4], c[4], c[4]], [c[5], c[4], c[5]]);
    for (const n of LENS) { full.push(Array.from({ length: n }, (_, i) => el.full[i % el.full.length]), Array.from({ length: n }, () => c[5])); }
    return { core: [[], [c[4]], [c[0]], [c[3]], [c[5]], [c[4], c[5]], [c[5], c[4]], c.slice(0, 3)], full: uniq(full) };
  }
  // record {a: num, b: str}
  const full: V[] = [];
  const fs = t.rec;
  const lists = fs.map(([, u]) => edgesOf(u, N, S).full);
  const mx = Math.max(...lists.map(l => l.length));
  for (let i = 0; i < mx; i++) { const o: any = {}; fs.forEach(([f], k) => o[f] = lists[k][i % lists[k].length]); full.push(o); }
  for (let i = 0; i < 12; i++) { const o: any = {}; fs.forEach(([f], k) => o[f] = lists[k][(i * 7 + k * 3) % lists[k].length]); full.push(o); }
  return { core: full.slice(0, 10), full: uniq(full) };
}

// all Q1 edge inputs for a program (argument arrays). Capped at MAXN; deterministic.
export function q1Edges(pr: Prog, MAXN = 1200): V[][] {
  const nums = new Set<number>(), strs = new Set<string>(); constants(pr.body, nums, strs);
  const N = numEdges([...nums]), S = strEdges([...strs]);
  const per = pr.params.map(([, t]) => edgesOf(t, N, S));
  const out: V[][] = [];
  if (per.length === 1) for (const v of per[0].full) out.push([v]);
  else {
    const [A, B] = per;
    // each param over its full list, the other over its core list
    for (const a of A.full) for (const b of B.core) out.push([a, b]);
    for (const b of B.full) for (const a of A.core) out.push([a, b]);
    // same-type params: diagonal and +-1 / +-0.5 neighbours
    if (ser(pr.params[0][1] as any) === ser(pr.params[1][1] as any)) for (const a of A.full) {
      out.push([a, a]);
      if (typeof a === 'number') out.push([a, a + 1], [a, a - 1], [a + 1, a], [a, a + 0.5], [a, nextUp(a)], [nextUp(a), a]);
      if (typeof a === 'string') out.push([a, a + 'a'], [a + 'a', a], [a, a.slice(1)], [a.slice(1), a]);
    }
  }
  const seen = new Set<string>(); const res: V[][] = [];
  for (const a of out) { const k = a.map(ser).join('|'); if (!seen.has(k)) { seen.add(k); res.push(a); } }
  if (res.length <= MAXN) return res;
  const R = rng(99); const keep = res.slice(0, MAXN / 2); const rest = res.slice(MAXN / 2);
  while (keep.length < MAXN) { const i = R.int(rest.length); keep.push(rest[i]); rest[i] = rest[rest.length - 1]; rest.pop(); }
  return keep;
}
