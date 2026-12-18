// 32-bit integer tricks
export function toUint32(x: number): number { return x >>> 0; }
export function toInt32(x: number): number { return x | 0; }

export function popcount(x: number): number {
  let v = x >>> 0, c = 0;
  while (v) { c += v & 1; v >>>= 1; }
  return c;
}

export function isPowerOfTwo(x: number): boolean {
  const v = x | 0;
  return v > 0 && (v & (v - 1)) === 0;
}

export function rotl(x: number, k: number): number {
  const s = k & 31;
  return ((x << s) | (x >>> (32 - s))) >>> 0;
}
