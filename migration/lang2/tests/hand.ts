// Hand-written test functions for lang2 (built-in Math calls). Each one must lift, print and match node exactly.
// one built-in at a time
export function tFloor(x: number): number { return Math.floor(x); }
export function tCeil(x: number): number { return Math.ceil(x); }
export function tRound(x: number): number { return Math.round(x); }
export function tTrunc(x: number): number { return Math.trunc(x); }
export function tAbs(x: number): number { return Math.abs(x); }
export function tSign(x: number): number { return Math.sign(x); }
export function tSqrt(x: number): number { return Math.sqrt(x); }
export function tMin(x: number, y: number): number { return Math.min(x, y); }
export function tMax(x: number, y: number): number { return Math.max(x, y); }
// n-ary and short forms of min/max
export function tMax3(a: number, b: number, c: number): number { return Math.max(a, b, c); }
export function tMin4(a: number, b: number, c: number, d: number): number { return Math.min(a, b, c, d); }
export function tMax1(a: number): number { return Math.max(a); }
export function tMin1(a: number): number { return Math.min(a); }
export function tMax0(a: number): number { return Math.max() + a; }
export function tMin0(a: number): number { return Math.min() - a; }
// argument order matters for zeros and NaN?  (must not: but check both orders)
export function tMaxRev(x: number, y: number): number { return Math.max(y, x); }
export function tMinZero(x: number): number { return Math.min(x, 0); }
export function tMaxNegZero(x: number): number { return Math.max(-0, x); }
export function tMinNegZero(x: number): number { return Math.min(x, -0); }
// nested
export function tClamp(x: number, lo: number, hi: number): number { return Math.min(Math.max(x, lo), hi); }
export function tRoundTo(x: number, step: number): number { return Math.round(x / step) * step; }
export function tFloorDiv(a: number, b: number): number { return Math.floor(a / b); }
export function tAbsDiff(a: number, b: number): number { return Math.abs(a - b); }
export function tHyp(a: number, b: number): number { return Math.sqrt(a * a + b * b); }
export function tSignAbs(x: number): number { return Math.sign(x) * Math.abs(x); }
export function tRoundNeg(x: number): number { return Math.round(-x); }
export function tNegRound(x: number): number { return -Math.round(x); }
export function tTruncSqrt(x: number): number { return Math.trunc(Math.sqrt(Math.abs(x))); }
export function tCeilFloor(x: number): number { return Math.ceil(x) - Math.floor(x); }
export function tRoundHalf(x: number): number { return Math.round(x + 0.5); }
export function tRoundCents(x: number): number { return Math.round(x * 100) / 100; }
export function tSqrtNeg(x: number): number { return Math.sqrt(-x); }
export function tFloorMod(a: number, b: number): number { return a - Math.floor(a / b) * b; }
export function tMaxAbs(a: number, b: number): number { return Math.max(Math.abs(a), Math.abs(b)); }
export function tDeep(a: number, b: number): number { return Math.floor(Math.sqrt(Math.max(a, b) * Math.min(a, b))) + Math.ceil(Math.trunc(a) / 3); }
export function tSignSign(x: number): number { return Math.sign(Math.sign(x) - 0.5); }
// with comparisons, conditions, booleans, const, if
export function tIsInt(x: number): boolean { return Math.floor(x) === x; }
export function tIsWhole(x: number): boolean { return Math.trunc(x) === x && Math.abs(x) < 1e15; }
export function tIsSquare(n: number): boolean { const r = Math.round(Math.sqrt(n)); return r * r === n; }
export function tPctBar(done: number, total: number): number {
  if (total <= 0) return 0;
  const p = Math.round((done / total) * 100);
  return Math.min(100, Math.max(0, p));
}
export function tBucket(x: number, size: number): number { return size > 0 ? Math.floor(x / size) : -1; }
export function tPick(flag: boolean, x: number, y: number): number { return flag ? Math.max(x, y) : Math.min(x, y); }
export function tDays(ms: number): number { const d = Math.trunc(ms / 86400000); return d < 0 ? Math.abs(d) : d; }
export function tCmpMath(a: number, b: number): boolean { return Math.ceil(a) > Math.floor(b) || Math.sign(a) !== Math.sign(b); }
export function tNear(a: number, b: number, eps: number): boolean { return Math.abs(a - b) <= Math.max(eps, 0); }
export function tPages(items: number, per: number): number {
  const p = Math.ceil(items / per);
  if (p !== p) return 0;
  return Math.max(1, p);
}
export function tMixed(x: number, y: number, on: boolean): number {
  const a = Math.round(x % 7);
  const b = Math.trunc(y) % 3;
  if (on && a > b) return Math.sqrt(a - b);
  return Math.sign(a - b) * Math.min(Math.abs(a), Math.abs(b), 5);
}
export function tSignOfZero(x: number): number { return 1 / Math.sign(x * 0); }
export function tRoundNegZero(x: number): number { return 1 / Math.round(x); }
export function tCeilNegZero(x: number): number { return 1 / Math.ceil(x); }
export function tTruncNegZero(x: number): number { return 1 / Math.trunc(x); }
export function tMinMaxZeros(x: number, y: number): number { return 1 / Math.max(Math.min(x, y), x * 0); }
export function tSqrtNegZero(x: number): number { return 1 / Math.sqrt(x); }
export function tBigRound(x: number): number { return Math.round(x * 4503599627370496); }
