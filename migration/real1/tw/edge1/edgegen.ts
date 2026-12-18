// edge1: GENERAL boundary questions from TYPE ORDER, not from per-bug rules.
// For every literal in the programs we look at (old program + our candidate), ask at the value and its neighbours IN THAT TYPE'S ORDER:
//   numbers: x, -x, nextUp, nextDown, (and -nextUp/-nextDown), plus the type's own edges (-0, NaN, +-Infinity, 0, 1, -1)
//   strings (UTF-16 order): s, successor s+"\u0000", predecessor-ish (last char - 1, with and without a "￿" tail), s minus last char, plus the type's
//           own edges ("", "\u0000", "\u0001", " ", "\u001f", "￿")
// then CROSS them: every slot (parameter, clock answer, read answer, ...) at a boundary value together with the OTHER slots at boundary values (pairs, triples).
import { ser, randArgs, rng } from '../core1/core.ts';
import type { V, E, R, Prog } from '../core1/core.ts';
import { constants } from '../core1_fix/edges_q1.ts';

const dv = new DataView(new ArrayBuffer(8));
const ord = (x: number): bigint => { dv.setFloat64(0, x); const b = dv.getBigInt64(0); return b < 0n ? -(b & 0x7fffffffffffffffn) : b; };
const unord = (o: bigint): number => { dv.setBigInt64(0, o < 0n ? ((-o) | (1n << 63n)) - (1n << 64n) : o); return dv.getFloat64(0); };
export const up = (x: number) => Number.isFinite(x) ? unord(ord(x) + 1n) : x;
export const dn = (x: number) => Number.isFinite(x) ? unord(ord(x) - 1n) : x;

export const NUM_CORE: number[] = [NaN, -0, 0, Infinity, -Infinity, 1, -1, 0.5, -0.5];
export const STR_CORE: string[] = ['', '\u0000', '\u0001', ' ', '\u001f', '￿', 'a'];
const uniqBy = <T>(a: T[], k: (x: T) => string): T[] => { const s = new Set<string>(); return a.filter(v => { const q = k(v); if (s.has(q)) return false; s.add(q); return true; }); };
export const uniqNums = (a: number[]) => uniqBy(a, x => Object.is(x, -0) ? 'm0' : String(x));
export const uniqStrs = (a: string[]) => uniqBy(a, x => x);

export function numBoundary(lits: number[]): number[] {
  const out = [...NUM_CORE];
  for (const c of lits) { if (!Number.isFinite(c)) continue; for (const x of [c, -c, up(c), dn(c), -up(c), -dn(c)]) out.push(x); }
  return uniqNums(out);
}
export function strBoundary(lits: string[], numLits: number[] = []): string[] {
  const out = [...STR_CORE];
  if (process.env.EDGEV === '2') {   // v2: strings also have a SIZE order: lengths next to every whole-number literal (and to every string literal's own length)
    for (const c of numLits) if (Number.isInteger(c) && c >= 0 && c <= 80) for (const d of [-1, 0, 1]) if (c + d >= 0) out.push('a'.repeat(c + d));
    for (const s of lits) for (const d of [-1, 0, 1]) if (s.length + d >= 0) out.push('a'.repeat(s.length + d));
    out.push('a'.repeat(15));
  }
  for (const s of lits) {
    out.push(s, s + '\u0000', s.slice(0, -1), s.slice(1));
    if (s.length) { const L = s.charCodeAt(s.length - 1), h = s.slice(0, -1); if (L > 0) out.push(h + String.fromCharCode(L - 1), h + String.fromCharCode(L - 1) + '￿'); if (L < 0xffff) out.push(h + String.fromCharCode(L + 1), h + String.fromCharCode(L + 1) + '\u0000'); }
    out.push('\u0000' + s);
  }
  return uniqStrs(out);
}
export function litsOf(...es: E[]): { nums: number[]; strs: string[] } {
  const n = new Set<number>(), s = new Set<string>(); for (const e of es) constants(e, n, s); return { nums: [...n], strs: [...s] };
}

// ---- generic crossing over slots ----
export type Slot<Q> = { vals: any[]; core: any[]; set: (q: Q, v: any) => void };
export function crossQuestions<Q>(mkBase: () => Q, slots: Slot<Q>[], R: R, o: { budget?: number } = {}): Q[] {
  // singles: every slot at every boundary value (all kept). Then the budget that is left is spread over PAIRS of slots (core x core first, then random
  // mixes), and one fifth of it over triples/quads of slots. Same budget = same cost whatever the number of slots.
  const out: Q[] = []; const budget = o.budget ?? 1000;
  const pick = <T>(a: T[]) => a[R.int(a.length)];
  for (const s of slots) for (const v of s.vals) { const q = mkBase(); s.set(q, v); out.push(q); }
  const left = Math.max(0, budget - out.length); const npairs = slots.length * (slots.length - 1) / 2;
  if (npairs > 0) {
    const perPair = Math.max(3, Math.floor(left * 0.8 / npairs));
    for (let a = 0; a < slots.length; a++) for (let c = a + 1; c < slots.length; c++) {
      const A = slots[a], C = slots[c]; const combos: [any, any][] = []; for (const x of A.core) for (const y of C.core) combos.push([x, y]);
      for (let i = combos.length - 1; i > 0; i--) { const j = R.int(i + 1); [combos[i], combos[j]] = [combos[j], combos[i]]; }
      for (let i = 0; i < perPair; i++) { const [x, y] = i < combos.length && i < perPair * 0.7 ? combos[i] : [pick(A.vals), pick(C.vals)]; const q = mkBase(); A.set(q, x); C.set(q, y); out.push(q); }
    }
  }
  if (slots.length >= 3) for (let i = 0, n = Math.floor(left * 0.2); i < n; i++) { const q = mkBase(); const k = 3 + R.int(Math.min(2, slots.length - 2)); const idx = [...slots.keys()].sort(() => R.r() - 0.5).slice(0, k); for (const j of idx) slots[j].set(q, R.r() < 0.5 ? pick(slots[j].vals) : pick(slots[j].core)); out.push(q); }
  return out;
}

// ---- pure programs (core1 world): slots = every number / string place inside the arguments ----
type PS = { path: (string | number)[]; kind: 'num' | 'str' | 'bool' };
function slotsOf(v: V, path: (string | number)[], out: PS[]) {
  if (typeof v === 'number') out.push({ path, kind: 'num' }); else if (typeof v === 'string') out.push({ path, kind: 'str' });
  else if (Array.isArray(v)) v.slice(0, 4).forEach((x, i) => slotsOf(x, [...path, i], out));
  else if (typeof v === 'object' && v) for (const f of Object.keys(v)) slotsOf((v as any)[f], [...path, f], out);
}
const clone = (v: V): V => Array.isArray(v) ? v.map(clone) : (v && typeof v === 'object') ? Object.fromEntries(Object.entries(v).map(([k, x]) => [k, clone(x)])) : v;
function setAt(args: V[], path: (string | number)[], val: V): V[] { const a = args.map(clone); let cur: any = a; for (let i = 0; i < path.length - 1; i++) cur = cur[path[i]]; cur[path[path.length - 1]] = val; return a; }
export function edgeQuestions(pr: Prog, progs: E[], R: R, nBases = 4): V[][] {
  const L = litsOf(...progs); const NV = numBoundary(L.nums), SV = strBoundary(L.strs, L.nums);
  const out: V[][] = [];
  for (let b = 0; b < nBases; b++) {
    const base = randArgs(pr, R); const sl: PS[] = []; base.forEach((v, i) => slotsOf(v, [i], sl));
    // list slots whose length is 0 have no element slots: give them one element so the boundary values have a place
    const slots: Slot<V[]>[] = sl.filter(s => s.kind !== 'bool').map(s => ({ vals: s.kind === 'num' ? NV : SV, core: s.kind === 'num' ? NUM_CORE : STR_CORE, set: (q: V[], v: any) => { const r = setAt(q, s.path, v); for (let i = 0; i < q.length; i++) q[i] = r[i]; } }));
    out.push(...crossQuestions(() => base.map(clone), slots, R, { budget: 400 }));
  }
  const seen = new Set<string>(); return out.filter(a => { const k = a.map(ser).join('|'); if (seen.has(k)) return false; seen.add(k); return true; });
}
