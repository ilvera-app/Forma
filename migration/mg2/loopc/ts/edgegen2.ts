// m14b: aimed questions in the loop's OWN generator (never the judge's sets):
//  - string LENGTHS c-2..c+2 for every whole-number literal (0..200) of the programs, plus fixed small/large lengths, crossed with other inputs
//  - subnormal and float-neighbour numbers (5e-324, 1e-323, 2.2e-308, k*5e-324, literal-scaled), crossed with other inputs
import { ser, randArgs, rng, runA, same } from '../../../toyworld/core1/core.ts';
import type { V, E, R, Prog } from '../../../toyworld/core1/core.ts';
import { q1Edges } from '../../../toyworld/core1_fix/edges_q1.ts';
import { numBoundary, strBoundary, litsOf, crossQuestions, uniqNums, NUM_CORE, STR_CORE, up, dn } from '../../../model/loop3fix/t1/edgegen.ts';
import type { Slot } from '../../../model/loop3fix/t1/edgegen.ts';

export const SUB = [5e-324, 1e-323, 1.5e-323, 2e-323, 4.9e-323, 1e-322, 1e-320, 1e-315, 1e-310, 2.2e-308, 2.3e-308, 1e-307, 4.4e-308];
const NUM_CORE2 = [...NUM_CORE, 5e-324, 1e-323, 2.2e-308];
export function subnormalVals(lits: number[]): number[] {
  const out: number[] = [];
  for (const s of SUB) { out.push(s, -s, up(s), dn(s)); }
  for (const c of lits) { if (!Number.isFinite(c) || c === 0) continue; for (const s of [5e-324, 1e-323, 2e-323, 2.2e-308, 1e-310]) for (const v of [s / c, s * c, -s / c, s / (c * c)]) if (Number.isFinite(v)) out.push(v, up(v), dn(v)); }
  return uniqNums(out.filter(x => !Number.isNaN(x)));
}
// m16b: sums / differences of PAIRS of literals (a literal in a callee meets another in the root: x = -(10 + 0.5))
export function withPairs(nums: number[]): number[] {
  const f = nums.filter(x => Number.isFinite(x) && Math.abs(x) < 1e6).slice(0, 14); const out = [...nums];
  for (let i = 0; i < f.length; i++) for (let j = i; j < f.length; j++) for (const v of [f[i] + f[j], f[i] - f[j], f[j] - f[i], -(f[i] + f[j])]) out.push(v);
  return uniqNums(out);
}
export function lengthSet(nums: number[], strs: string[]): number[] {
  const s = new Set<number>(); for (let i = 0; i <= 16; i++) s.add(i); for (const x of [20, 24, 32, 40, 48, 64, 100]) s.add(x);
  for (const c of nums) if (Number.isInteger(c) && c >= 0 && c <= 200) for (const d of [-2, -1, 0, 1, 2]) if (c + d >= 0) s.add(c + d);
  for (const t of strs) for (const d of [-1, 0, 1]) if (t.length + d >= 0) s.add(t.length + d);
  return [...s].sort((a, b) => a - b);
}
const mkStr = (L: number, v: number) => { let o = ''; for (let i = 0; i < L; i++) o += String.fromCharCode(97 + ((i + v) % 3)); return o; };
type PS = { path: (string | number)[]; kind: 'num' | 'str' | 'bool' };
function slotsOf(v: V, path: (string | number)[], out: PS[]) {
  if (typeof v === 'number') out.push({ path, kind: 'num' }); else if (typeof v === 'string') out.push({ path, kind: 'str' });
  else if (Array.isArray(v)) v.slice(0, 4).forEach((x, i) => slotsOf(x, [...path, i], out));
  else if (typeof v === 'object' && v) for (const f of Object.keys(v)) slotsOf((v as any)[f], [...path, f], out);
}
const clone = (v: V): V => Array.isArray(v) ? v.map(clone) : (v && typeof v === 'object') ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, clone(x)])) : v;
function setAt(args: V[], path: (string | number)[], val: V): V[] { const a = args.map(clone); let cur: any = a; for (let i = 0; i < path.length - 1; i++) cur = cur[path[i]]; cur[path[path.length - 1]] = val; return a; }
const dedupe = (qs: V[][]) => { const seen = new Set<string>(); return qs.filter(a => { const k = a.map(ser).join('|'); if (seen.has(k)) return false; seen.add(k); return true; }); };

// aimed questions only (lengths x others, subnormals x others)
export function aimedQuestions(pr: Prog, progs: E[], R: R, nBases = 3, extraNums: number[] = []): V[][] {
  const L = litsOf(...progs); const nums = [...L.nums, ...extraNums]; const LS = lengthSet(nums, L.strs); const SB = subnormalVals(nums); const NB = numBoundary(nums);
  const out: V[][] = [];
  for (let b = 0; b < nBases; b++) {
    const base = randArgs(pr, R); const sl: PS[] = []; base.forEach((v, i) => slotsOf(v, [i], sl));
    const put = (q: V[], s: PS, v: any) => { const r = setAt(q, s.path, v); for (let i = 0; i < q.length; i++) q[i] = r[i]; };
    const strS = sl.filter(s => s.kind === 'str'), numS = sl.filter(s => s.kind === 'num');
    for (const s of strS) for (const l of LS) {
      const q = base.map(clone); put(q, s, mkStr(l, b)); out.push(q);
      const q2 = base.map(clone); put(q2, s, mkStr(l, b + 1));
      for (const o of strS) if (o !== s) put(q2, o, mkStr(LS[R.int(LS.length)], b));
      for (const n of numS) if (R.r() < 0.6) put(q2, n, R.r() < 0.5 ? NB[R.int(NB.length)] : NUM_CORE2[R.int(NUM_CORE2.length)]);
      out.push(q2);
    }
    for (const s of numS) for (const v of SB) {
      const q = base.map(clone); put(q, s, v); out.push(q);
      const q2 = base.map(clone); put(q2, s, v); for (const o of numS) if (o !== s) put(q2, o, R.r() < 0.5 ? SB[R.int(SB.length)] : (R.r() < 0.5 ? NB[R.int(NB.length)] : NUM_CORE2[R.int(NUM_CORE2.length)]));
      for (const o of strS) if (R.r() < 0.5) put(q2, o, mkStr(LS[R.int(LS.length)], b));
      out.push(q2);
    }
  }
  return dedupe(out);
}

// the loop's edge questions: edge1/loop3fix questions (v2 lengths ON, subnormals added) + aimed ones
export function edgeQuestions2(pr: Prog, progs: E[], R: R, nBases = 4): V[][] {
  process.env.EDGEV = '2';
  const L = litsOf(...progs); L.nums = withPairs(L.nums); const NV = uniqNums([...numBoundary(L.nums), ...subnormalVals(L.nums)]); const SV = strBoundary(L.strs, L.nums);
  const out: V[][] = [];
  for (let b = 0; b < nBases; b++) {
    const base = randArgs(pr, R); const sl: PS[] = []; base.forEach((v, i) => slotsOf(v, [i], sl));
    const slots: Slot<V[]>[] = sl.filter(s => s.kind !== 'bool').map(s => ({ vals: s.kind === 'num' ? NV : SV, core: s.kind === 'num' ? NUM_CORE2 : STR_CORE, set: (q: V[], v: any) => { const r = setAt(q, s.path, v); for (let i = 0; i < q.length; i++) q[i] = r[i]; } }));
    out.push(...crossQuestions(() => base.map(clone), slots, R, { budget: 400 }));
  }
  out.push(...aimedQuestions(pr, progs, R, 3));
  return dedupe(out);
}

export function counterExamples2(pr: Prog, built: E, pool: V[][], poolOut: V[], Rq: any, CEXN = 12, extra: E[] = []): [V[], V][] {
  const cand: Prog = { params: pr.params, ret: pr.ret, body: built }; const cex: [V[], V][] = [];
  for (let i = 0; i < pool.length && cex.length < CEXN; i++) { let o: V; try { o = runA(cand, pool[i]); } catch { o = '<threw>'; } if (!same(o, poolOut[i])) cex.push([pool[i], poolOut[i]]); }
  if (!cex.length) for (const a of edgeQuestions2(pr, [pr.body, built, ...extra], Rq)) { let o: V; try { o = runA(cand, a); } catch { o = '<threw>'; } let w: V; try { w = runA(pr, a); } catch { continue; } if (!same(o, w)) { cex.push([a, w]); if (cex.length >= CEXN) break; } }
  return cex;
}
export function makePool2(pr: Prog, seed: number): { pool: V[][]; poolOut: V[] } {
  const q1 = q1Edges(pr); const Rp = rng(seed + 6); const rp: V[][] = []; for (let i = 0; i < 4000; i++) rp.push(randArgs(pr, Rp));
  const sc: V[][] = []; const mags = [1e-16, 2.2e-16, 1.1e-16, 1e-17, 1e-15, 1e-160, 3e-80, 1e-40, 1e-18, 1e18, 7e40, 1e80, 1e160, 3e250, 1e-250, ...SUB]; const Rs = rng(seed + 8);
  pr.params.forEach(([_n, t]: any, j: number) => { if (t !== 'num') return; for (let i = 0; i < 80; i++) for (const m of [mags[i % mags.length], -mags[(i + 3) % mags.length]]) { const a = randArgs(pr, Rs).slice(); a[j] = m; sc.push(a); } });
  const pool = [...q1, ...sc, ...rp]; return { pool, poolOut: pool.map(a => { try { return runA(pr, a); } catch { return '<threw>' as any; } }) };
}
