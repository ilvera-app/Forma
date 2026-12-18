// Q5 = type-general edges (once per type, no program knowledge).  Q4 = questions chosen by looking inside OUR candidate:
// its literals (+ neighbours) and the points where its output flips (found by sweeping and bisecting on doubles).
import { runA, ser, rng, randArgs } from '../core1/core.ts';
import type { Prog, V, T, E, R } from '../core1/core.ts';
import { constants } from '../core1_fix/edges_q1.ts';

const dv = new DataView(new ArrayBuffer(8));
const ord = (x: number): bigint => { dv.setFloat64(0, x); const b = dv.getBigInt64(0); return b < 0n ? -(b & 0x7fffffffffffffffn) : b; };
const unord = (o: bigint): number => { dv.setBigInt64(0, o < 0n ? ((-o) | (1n << 63n)) - (1n << 64n) : o); return dv.getFloat64(0); };
export const up = (x: number) => Number.isFinite(x) ? unord(ord(x) + 1n) : x;
export const dn = (x: number) => Number.isFinite(x) ? unord(ord(x) - 1n) : x;
const uniq = (a: V[]): V[] => { const s = new Set<string>(); return a.filter(v => { const k = ser(v); if (s.has(k)) return false; s.add(k); return true; }); };

// ---------------- Q5 ----------------
const Q5NUM = [NaN, Infinity, -Infinity, 0, -0, 1, -1, 0.5, -0.5, 1.5, 2 ** 31 - 1, 2 ** 31, 2 ** 32, 2 ** 53 - 1, 2 ** 53, -(2 ** 53), 1e21, 1e-7, 1e-6, 123456789, 99, 100, 1e300, Number.MAX_VALUE, -Number.MAX_VALUE, Number.MIN_VALUE, -Number.MIN_VALUE, 2.2250738585072014e-308, 255, 256, 65535, 65536];
const Q5STR = ['', '\u0000', '\u0001', '\t', '\n', '\r', '\u001f', ' ', '\u007f', '\u0080', 'ÿ', 'Ā', '߿', 'ࠀ', '퟿', '\ud800', '\udbff', '\udc00', '\udfff', '', '﻿', '￿',
  '\u0000a', 'a\u0000', '\u0000\u0000', '￿a', 'a￿', '￿￿', '😀', '\ude00\ud83d', '\ud800\ud800', '\udc00\udc00', '\ud83d', '\ude00', 'a\ud800', '\ud800a',
  'a'.repeat(100), 'a'.repeat(120), 'ab'.repeat(50), ' '.repeat(50), '\u0000'.repeat(10), '￿'.repeat(5), 'hello world', 'A', 'Z', 'z', '{', '~', '0', '9', ':'];
function q5Of(t: T): { core: V[]; full: V[] } {
  if (t === 'num') return { core: Q5NUM.slice(0, 12), full: Q5NUM };
  if (t === 'str') return { core: ['', '\u0000', '\u001f', ' ', 'a', '￿', '\ud800', '\u0000a', 'a'.repeat(100)], full: Q5STR };
  if (t === 'bool') return { core: [true, false], full: [true, false] };
  if ('list' in t) {
    const el = q5Of(t.list); const full: V[] = [[]];
    for (const v of el.full) full.push([v]);
    for (const a of el.core) for (const b of el.core) full.push([a, b]);
    full.push(Array.from({ length: 100 }, (_, i) => el.core[i % el.core.length]), Array.from({ length: 150 }, () => el.core[1 % el.core.length]), Array.from({ length: 30 }, () => el.core[0]));
    if (typeof t.list !== 'string' && 'list' in t.list) full.push([[]], [[], []], [[[]]]);   // nested empty
    return { core: [[], [el.core[0]], [el.core[1 % el.core.length]], [el.core[0], el.core[1 % el.core.length]], [el.core[2 % el.core.length], el.core[0]]], full: uniq(full) };
  }
  const lists = t.rec.map(([, u]) => q5Of(u).full); const mx = Math.max(...lists.map(l => l.length)); const full: V[] = [];
  for (let i = 0; i < mx; i++) { const o: any = {}; t.rec.forEach(([f], k) => o[f] = lists[k][i % lists[k].length]); full.push(o); }
  for (let i = 0; i < 20; i++) { const o: any = {}; t.rec.forEach(([f], k) => o[f] = lists[k][(i * 5 + k * 11) % lists[k].length]); full.push(o); }
  return { core: full.slice(0, 8), full: uniq(full) };
}
export function q5Edges(pr: Prog, MAXN = 1500): V[][] {
  const per = pr.params.map(([, t]) => q5Of(t)); const out: V[][] = [];
  if (per.length === 1) per[0].full.forEach(v => out.push([v]));
  else { const [A, B] = per; for (const a of A.full) for (const b of B.core) out.push([a, b]); for (const b of B.full) for (const a of A.core) out.push([a, b]);
    if (JSON.stringify(pr.params[0][1]) === JSON.stringify(pr.params[1][1])) for (const a of A.full) out.push([a, a]); }
  const seen = new Set<string>(); const res = out.filter(a => { const k = a.map(ser).join('|'); if (seen.has(k)) return false; seen.add(k); return true; });
  if (res.length <= MAXN) return res; const R = rng(77); const keep = res.slice(0, MAXN / 2), rest = res.slice(MAXN / 2);
  while (keep.length < MAXN) { const i = R.int(rest.length); keep.push(rest[i]); rest[i] = rest[rest.length - 1]; rest.pop(); } return keep;
}

// ---------------- Q4 ----------------
type Slot = { path: (string | number)[]; kind: 'num' | 'str' | 'list' };
function slots(v: V, path: (string | number)[], out: Slot[]) {
  if (typeof v === 'number') out.push({ path, kind: 'num' });
  else if (typeof v === 'string') out.push({ path, kind: 'str' });
  else if (Array.isArray(v)) { out.push({ path, kind: 'list' }); v.forEach((x, i) => slots(x, [...path, i], out)); }
  else if (typeof v === 'object') for (const f of Object.keys(v)) slots(v[f], [...path, f], out);
}
function clone(v: V): V { return Array.isArray(v) ? v.map(clone) : (typeof v === 'object' ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, clone(x)])) : v); }
function setAt(args: V[], path: (string | number)[], val: V): V[] {
  const a = args.map(clone); let cur: any = a; for (let i = 0; i < path.length - 1; i++) cur = cur[path[i]]; cur[path[path.length - 1]] = val; return a;
}
function getAt(args: V[], path: (string | number)[]): V { let cur: any = args; for (const p of path) cur = cur[p]; return cur; }

// literal-based questions (numbers: c, neighbours; strings: c, just below / above in UTF-16 order; lengths c-1,c,c+1)
export function literalQuestions(pr: Prog, cand: E, R: R): V[][] {
  const nums = new Set<number>(), strs = new Set<string>(); constants(cand, nums, strs);
  const NV: number[] = [], SV: string[] = [];
  for (const c of nums) { if (!Number.isFinite(c)) continue; for (const x of [c, -c, up(c), dn(c), c + 0.5, c - 0.5, c + 1, c - 1, Math.round(c), Math.floor(c) + 0.5]) NV.push(x); }
  for (const c of strs) {
    SV.push(c, c + '\u0000', '\u0000' + c, c + '￿', '￿' + c, c + c, '\u0000', '￿');
    if (c.length) { const L = c.charCodeAt(c.length - 1), h = c.slice(0, -1); const below = String.fromCharCode((L + 0xffff) & 0xffff), above = String.fromCharCode((L + 1) & 0xffff);
      SV.push(h, h + above, h + below, h + below + '￿', h + above + '\u0000', c.slice(1), '\u0000' + c.slice(1), c.toUpperCase(), c.toLowerCase()); }
  }
  const LENS = new Set<number>(); for (const c of nums) if (Number.isInteger(c) && c >= 0 && c <= 200) for (const n of [c - 1, c, c + 1]) if (n >= 0) LENS.add(n);
  for (const c of strs) for (const n of [c.length - 1, c.length, c.length + 1]) if (n >= 0) LENS.add(n);
  const out: V[][] = [];
  for (let b = 0; b < 6; b++) {
    const base = randArgs(pr, R); const sl: Slot[] = []; base.forEach((v, i) => slots(v, [i], sl));
    for (const s of sl) {
      if (s.kind === 'num') for (const x of NV) out.push(setAt(base, s.path, x));
      else if (s.kind === 'str') { for (const x of SV) out.push(setAt(base, s.path, x)); for (const n of LENS) out.push(setAt(base, s.path, 'a'.repeat(n))); }
      else { const cur = getAt(base, s.path) as V[]; if (cur.length) for (const n of LENS) out.push(setAt(base, s.path, Array.from({ length: n }, (_, i) => clone(cur[i % cur.length])))); }
    }
  }
  return out;
}

// flip points: sweep one slot (or a random line through all numeric slots) over a coarse grid; where the candidate's output changes between
// neighbours, bisect to the exact boundary (doubles: adjacent; chars: adjacent code; lengths: adjacent). Ask both sides and further neighbours.
const GRID: number[] = (() => { const g = [0]; for (let k = -30; k <= 30; k += 1) { g.push(2 ** k, -(2 ** k)); } for (const e of [-300, -200, -100, -50, 50, 100, 200, 300]) g.push(10 ** e, -(10 ** e)); for (let i = -12; i <= 12; i++) g.push(i / 2, i / 4 + 0.01); g.push(Infinity, -Infinity); return [...new Set(g)].sort((a, b) => a - b); })();
function bisect(f: (x: number) => string, lo: number, hi: number, flo: string): [number, number] {       // flo = f(lo) != f(hi); returns adjacent doubles
  let a = ord(lo), b = ord(hi);
  for (let i = 0; i < 70 && b - a > 1n; i++) { const m = (a + b) / 2n; const x = unord(m); if (f(x) === flo) a = m; else b = m; }
  return [unord(a), unord(b)];
}
export function flipQuestions(pr: Prog, cand: E, R: R, nBase = 10, maxPerLine = 8): V[][] {
  const p: Prog = { params: pr.params, ret: pr.ret, body: cand };
  const run = (a: V[]) => { try { return ser(runA(p, a)); } catch { return 'ERR'; } };
  const out: V[][] = [];
  for (let b = 0; b < nBase; b++) {
    const base = randArgs(pr, R); const sl: Slot[] = []; base.forEach((v, i) => slots(v, [i], sl));
    const nsl = sl.filter(s => s.kind === 'num'), ssl = sl.filter(s => s.kind === 'str'), lsl = sl.filter(s => s.kind === 'list');
    const lines: ((t: number) => V[])[] = [];
    for (const s of nsl.slice(0, 3)) lines.push(t => setAt(base, s.path, t));
    if (nsl.length) for (let l = 0; l < 3; l++) { const d = nsl.map(() => (R.r() - 0.5) * 4); lines.push(t => { let a = base.map(clone); nsl.forEach((s, i) => { a = setAt(a, s.path, (getAt(base, s.path) as number) + t * d[i]); }); return a; }); }
    for (const ln of lines) {
      const f = (t: number) => run(ln(t)); let prev = f(GRID[0]), nf = 0;
      for (let i = 1; i < GRID.length && nf < maxPerLine; i++) {
        const cur = f(GRID[i]);
        if (cur !== prev) { const [lo, hi] = bisect(f, GRID[i - 1], GRID[i], prev); nf++; for (const x of [dn(lo), lo, hi, up(hi), Math.round(lo), Math.round(hi)]) out.push(ln(x)); }
        prev = cur;
      }
    }
    for (const s of ssl.slice(0, 2)) {
      for (const mk of [(c: number) => String.fromCharCode(c), (c: number) => 'a' + String.fromCharCode(c)]) {
        const f = (c: number) => run(setAt(base, s.path, mk(c))); let prev = f(0), nf = 0;
        for (let c = 257; nf < maxPerLine; c += 257) {
          const cc = Math.min(c, 65535); const cur = f(cc);
          if (cur !== prev) { let a = Math.max(0, cc - 257), z = cc; while (z - a > 1) { const m = (a + z) >> 1; if (f(m) === prev) a = m; else z = m; } nf++; for (const x of [a - 1, a, z, z + 1]) if (x >= 0 && x < 65536) out.push(setAt(base, s.path, mk(x))); }
          prev = cur;
          if (cc === 65535) break;
        }
      }
      const fl = (n: number) => run(setAt(base, s.path, 'a'.repeat(n))); const LG = [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 32, 50, 64, 100, 120];
      let prev = fl(0); for (let i = 1; i < LG.length; i++) { const cur = fl(LG[i]); if (cur !== prev) { let a = LG[i - 1], z = LG[i]; while (z - a > 1) { const m = (a + z) >> 1; if (fl(m) === prev) a = m; else z = m; } for (const x of [a, z, z + 1]) out.push(setAt(base, s.path, 'a'.repeat(x))); } prev = cur; }
    }
    for (const s of lsl.slice(0, 2)) {
      const cur0 = getAt(base, s.path) as V[]; if (!cur0.length) continue;
      const mkl = (n: number) => setAt(base, s.path, Array.from({ length: n }, (_, i) => clone(cur0[i % cur0.length])));
      const LG = [0, 1, 2, 3, 4, 5, 6, 8, 10, 12, 16, 20, 32, 50, 64, 100]; let prev = run(mkl(0));
      for (let i = 1; i < LG.length; i++) { const cur = run(mkl(LG[i])); if (cur !== prev) { let a = LG[i - 1], z = LG[i]; while (z - a > 1) { const m = (a + z) >> 1; if (run(mkl(m)) === prev) a = m; else z = m; } for (const x of [a, z, z + 1]) out.push(mkl(x)); } prev = cur; }
    }
  }
  return out;
}
export function q4Questions(pr: Prog, cand: E, R: R): V[][] {
  const seen = new Set<string>(); const res: V[][] = [];
  for (const a of [...literalQuestions(pr, cand, R), ...flipQuestions(pr, cand, R)]) { const k = a.map(ser).join('|'); if (!seen.has(k)) { seen.add(k); res.push(a); } }
  return res;
}
