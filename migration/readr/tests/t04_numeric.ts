// numeric helpers
export function clamp(x: number, lo: number, hi: number): number {
  return Math.min(Math.max(x, lo), hi);
}

export function lerp(a: number, b: number, t: number): number {
  return a + (b - a) * t;
}

export function roundTo(x: number, digits: number): number {
  const f = Math.pow(10, digits);
  return Math.round(x * f) / f;
}

export function isPrime(n: number): boolean {
  if (!Number.isInteger(n) || n < 2) return false;
  if (n > 1e7) return false;
  for (let d = 2; d * d <= n; d++) if (n % d === 0) return false;
  return true;
}

export function gcd(a: number, b: number): number {
  a = Math.abs(Math.trunc(a)); b = Math.abs(Math.trunc(b));
  if (!Number.isFinite(a) || !Number.isFinite(b)) return NaN;
  let steps = 0;
  while (b !== 0 && steps++ < 2000) { const t = a % b; a = b; b = t; }
  return a;
}

export function sign3(x: number): number {
  return x > 0 ? 1 : x < 0 ? -1 : x;
}
