// JUDGE EDGE SET: written separately from edges_q1.ts (different construction, no shared helpers, does NOT look at the program's
// constants; only the parameter types). Grid of numbers + specials + ulp neighbours, all short strings over an alphabet, lists built
// from those, records zipped; two-parameter programs: full product when small, else a seeded sample of the product + same-value pairs.
import type { Prog, V, T } from '../core1/core.ts';

const f64 = new Float64Array(1), i64 = new BigInt64Array(f64.buffer);
const ulpStep = (x: number, d: number): number => {      // move d ulps (d = +-1) along the real line
  if (x === 0) return d > 0 ? 5e-324 : -5e-324;
  f64[0] = x; i64[0] += BigInt((x > 0) === (d > 0) ? 1 : -1); return f64[0];
};
function key(v: V): string { return typeof v === 'number' ? (Object.is(v, -0) ? 'm0' : 'n' + v) : JSON.stringify(v, (_k, x) => typeof x === 'number' ? (Object.is(x, -0) ? 'm0' : Number.isNaN(x) ? 'NaN' : x === Infinity ? 'Inf' : x === -Infinity ? '-Inf' : x) : x); }
function dedup<X extends V>(a: X[]): X[] { const m = new Map<string, X>(); for (const v of a) if (!m.has(key(v))) m.set(key(v), v); return [...m.values()]; }

export function judgeNums(): number[] {
  const a: number[] = [];
  for (let q = -24; q <= 64; q++) a.push(q / 4);                 // quarters from -6 to 16
  for (const k of [20, 32, 64, 100, 255, 256, 1000, 65535, 2 ** 31 - 1, 2 ** 31, 2 ** 32, 2 ** 52, 2 ** 53 - 1, 2 ** 53, 2 ** 53 + 1, 2 ** 64, 1e21, 1e308]) a.push(k, -k);
  for (const x of [0.1, 0.2, 0.3, 1 / 3, 2 / 3, 0.7, 1e-7, 1e-300, 2.2250738585072014e-308, 5e-324, Number.EPSILON]) a.push(x, -x);
  a.push(NaN, Infinity, -Infinity, -0, 1.7976931348623157e308, -1.7976931348623157e308);
  for (let k = -3; k <= 12; k++) a.push(ulpStep(k, 1), ulpStep(k, -1));
  for (const h of [0.5, -0.5, 1.5, 2.5, 9.5, 10.5]) a.push(ulpStep(h, 1), ulpStep(h, -1));
  return dedup(a);
}
export function judgeStrs(): string[] {
  const alpha = ['a', 'b', 'z', ' ', '-', 'A', '0', 'é', '😀', '\ud800', '\udc00', '\u0000', '￿'];
  const a: string[] = [''];
  for (const x of alpha) a.push(x);
  for (const x of alpha) for (const y of alpha) a.push(x + y);
  a.push('aaa', 'abc', 'a-b', ' - ', 'aa-', '--', '---', 'a a', 'abab', 'hello world', '\udc00\ud800', '\ud83d', '\ude00');
  return dedup(a);
}
function valuesOf(t: T, depth = 0): V[] {
  if (t === 'num') return judgeNums();
  if (t === 'str') return judgeStrs();
  if (t === 'bool') return [false, true];
  if ('list' in t) {
    const el = valuesOf(t.list, depth + 1);
    const small = el.filter((_, i) => i % Math.max(1, Math.floor(el.length / 9)) === 0).slice(0, 10);
    const r: V[] = [[]];
    for (const v of el) r.push([v]);
    for (const x of small) for (const y of small) r.push([x, y]);
    for (const x of small) r.push([x, x, x], [x, small[1], x], [small[2], x, small[3], x]);
    for (let i = 0; i + 4 <= el.length; i += 7) r.push(el.slice(i, i + 4));
    return dedup(r);
  }
  const cols = t.rec.map(([, u]) => valuesOf(u, depth + 1));
  const n = Math.max(...cols.map(c => c.length));
  const r: V[] = [];
  for (let i = 0; i < n; i++) { const o: any = {}; t.rec.forEach(([f], k) => o[f] = cols[k][(i * (k + 1)) % cols[k].length]); r.push(o); }
  return dedup(r);
}
// deterministic LCG (not core's rng)
function lcg(seed: number) { let s = seed >>> 0; return () => { s = (Math.imul(s, 1103515245) + 12345) >>> 0; return s / 4294967296; }; }

export function judgeEdges(pr: Prog, LIMIT = 4000): V[][] {
  const vs = pr.params.map(([, t]) => valuesOf(t));
  if (vs.length === 1) return vs[0].map(v => [v]);
  const [A, B] = vs; const r: V[][] = [];
  if (A.length * B.length <= LIMIT) { for (const a of A) for (const b of B) r.push([a, b]); return r; }
  const same = JSON.stringify(pr.params[0][1]) === JSON.stringify(pr.params[1][1]);
  if (same) for (const a of A) r.push([a, a]);
  const u = lcg(7 + A.length * 31 + B.length);
  const seen = new Set(r.map(x => key(x[0]) + '#' + key(x[1])));
  while (r.length < LIMIT) { const a = A[Math.floor(u() * A.length)], b = B[Math.floor(u() * B.length)]; const k = key(a) + '#' + key(b); if (!seen.has(k)) { seen.add(k); r.push([a, b]); } }
  return r;
}
