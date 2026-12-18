// THIRD JUDGE SET (new code, shares nothing with edges_judge.ts / edges_q1.ts / q45.ts). Only looks at parameter types.
// Strings: ALL strings up to length 3 over a tiny alphabet that includes control chars + a few longer ones.
// Numbers: integers, halves, thirds-ish, many doubles within a few ulps of integers and halves, sqrt-like and powers.
// Lists: all lists up to length 2 over a small element set, plus a few length 3-5. Records: element-wise mix.
// Two params: product when small, else a xorshift sample (not the other judges' sample).
import type { Prog, V, T } from '../core1/core.ts';

const dv = new DataView(new ArrayBuffer(8));
function ulps(x: number, n: number): number {          // move n ulps (n may be negative) via ordered bit pattern
  if (!Number.isFinite(x)) return x;
  dv.setFloat64(0, x); let b = dv.getBigInt64(0);
  let o = b < 0n ? -(b & 0x7fffffffffffffffn) : b;      // ordered integer
  o += BigInt(n);
  b = o < 0n ? ((-o) | (1n << 63n)) - (1n << 64n) : o;
  dv.setBigInt64(0, b); return dv.getFloat64(0);
}
function k(v: V): string { return JSON.stringify(v, (_k, x) => typeof x === 'number' ? (Object.is(x, -0) ? 'm0' : Number.isNaN(x) ? 'nan' : !Number.isFinite(x) ? 'inf' + Math.sign(x) : x) : x); }
function uniq(a: V[]): V[] { const m = new Map<string, V>(); for (const v of a) { const s = k(v); if (!m.has(s)) m.set(s, v); } return [...m.values()]; }
function nums(): number[] {
  const a: number[] = [];
  for (let i = -15; i <= 25; i++) { a.push(i); for (const d of [-2, -1, 1, 2]) a.push(ulps(i, d)); }
  for (let i = -15; i <= 25; i++) { a.push(i + 0.5); for (const d of [-1, 1]) a.push(ulps(i + 0.5, d)); }
  for (const e of [1e-12, 1e-9, 1e-6, 1e-3]) for (const i of [0, 1, 2, 10, -1]) { a.push(i + e, i - e); }
  for (const d of [3, 7, 9, 11]) for (const i of [-2, -1, 1, 2, 3]) a.push(i / d);
  for (const x of [Math.SQRT2, Math.SQRT1_2, Math.PI, Math.E, 0.7071067811865476, 0.7071067811865475, 0.7071067811865477, 1.4142135623730951]) a.push(x, -x);
  for (let e = -320; e <= 308; e += 16) a.push(10 ** e, -(10 ** e));
  for (let e = 0; e <= 64; e += 4) a.push(2 ** e, -(2 ** e), 2 ** e - 1, 2 ** e + 1);
  a.push(NaN, Infinity, -Infinity, -0, 0, Number.MAX_VALUE, -Number.MAX_VALUE, Number.MIN_VALUE, -Number.MIN_VALUE, Number.MAX_SAFE_INTEGER, Number.MIN_SAFE_INTEGER, Number.EPSILON);
  return uniq(a) as number[];
}
function strs(): string[] {
  const al = ['', '\u0000', '\u0001', ' ', 'a', '\ud800', '￿'];
  const out: string[] = [];
  const go = (p: string, d: number) => { out.push(p); if (d === 0) return; for (const c of al.slice(1)) go(p + c, d - 1); };
  go('', 3);
  for (const x of ['b', 'z', '-', '0', 'é', '😀', '\t', '\n', '\u007f', '\udc00', '😀', '\ude00\ud83d']) out.push(x, x + 'a', 'a' + x, x + '\u0000', '\u0000' + x);
  out.push('hello world', 'a'.repeat(10), 'a'.repeat(11), 'ab'.repeat(20), ' '.repeat(5), '\u0000'.repeat(4), 'hello', 'Hello', 'a-b-c', '0123456789');
  return uniq(out) as string[];
}
function vals(t: T): V[] {
  if (t === 'num') return nums();
  if (t === 'str') return strs();
  if (t === 'bool') return [true, false];
  if ('list' in t) {
    const el = vals(t.list); const n = el.length;
    const sm = [0, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144].filter(i => i < n).map(i => el[i]);
    const r: V[] = [[]];
    for (const x of sm) r.push([x]);
    for (const x of sm) for (const y of sm) r.push([x, y]);
    for (let i = 0; i < n; i += 3) r.push([el[i]], [el[i], el[(i * 7 + 1) % n]]);
    for (let i = 0; i < n; i += 11) r.push([el[i], el[(i + 1) % n], el[(i + 2) % n]], [el[i], el[i], el[i], el[i], el[i]]);
    return uniq(r);
  }
  const cols = t.rec.map(([, u]) => vals(u)); const m = Math.max(...cols.map(c => c.length));
  const r: V[] = [];
  for (let i = 0; i < m; i++) { const o: any = {}; t.rec.forEach(([f], j) => o[f] = cols[j][(i * (2 * j + 1) + j) % cols[j].length]); r.push(o); }
  for (let i = 0; i < 300; i++) { const o: any = {}; t.rec.forEach(([f], j) => o[f] = cols[j][(i * 13 + j * 29) % cols[j].length]); r.push(o); }
  return uniq(r);
}
export function judge3Edges(pr: Prog, LIMIT = 5000): V[][] {
  const vs = pr.params.map(([, t]) => vals(t));
  if (vs.length === 1) return vs[0].map(v => [v]);
  const [A, B] = vs; const r: V[][] = [];
  if (A.length * B.length <= LIMIT) { for (const a of A) for (const b of B) r.push([a, b]); return r; }
  let s = 2463534242 >>> 0; const xr = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; };
  const seen = new Set<string>();
  const sameT = JSON.stringify(pr.params[0][1]) === JSON.stringify(pr.params[1][1]);
  if (sameT) for (let i = 0; i < A.length; i++) { r.push([A[i], A[(i + 1) % A.length]], [A[i], A[i]]); }
  while (r.length < LIMIT) { const a = A[Math.floor(xr() * A.length)], b = B[Math.floor(xr() * B.length)]; const q = k(a) + '#' + k(b); if (!seen.has(q)) { seen.add(q); r.push([a, b]); } }
  return r;
}
if (process.argv[1]?.endsWith('judge3.ts')) { console.log(nums().length, strs().length, ulps(1, 1), ulps(1, -1), ulps(0, 1), ulps(-1, 1), ulps(-0, -1)); }
