// small matrices as nested arrays
export function transpose(m: number[][]): number[][] {
  if (m.length === 0) return [];
  const w = Math.min(...m.map(r => r.length));
  const out: number[][] = [];
  for (let j = 0; j < w; j++) out.push(m.map(r => r[j]));
  return out;
}

export function dot(a: number[], b: number[]): number {
  if (a.length !== b.length) throw new Error(`length mismatch ${a.length} vs ${b.length}`);
  let s = 0;
  for (let i = 0; i < a.length; i++) s += a[i] * b[i];
  return s;
}

export function identity(n: number): number[][] {
  if (!Number.isInteger(n) || n < 0 || n > 20) throw new RangeError('bad size');
  return Array.from({ length: n }, (_, i) => Array.from({ length: n }, (_, j) => (i === j ? 1 : 0)));
}
