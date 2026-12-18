// statistics with Math
function sorted(a: number[]): number[] { return [...a].sort((x, y) => x - y); }

export function mean(a: number[]): number {
  if (a.length === 0) return NaN;
  let s = 0;
  for (const x of a) s += x;
  return s / a.length;
}

export function median(a: number[]): number {
  const s = sorted(a.filter(x => !Number.isNaN(x)));
  if (!s.length) return NaN;
  const m = s.length >> 1;
  return s.length % 2 ? s[m] : (s[m - 1] + s[m]) / 2;
}

export function variance(a: number[]): number {
  const m = mean(a);
  return mean(a.map(x => (x - m) ** 2));
}

export function stddev(a: number[]): number {
  return Math.sqrt(variance(a));
}

export function hypot2(x: number, y: number): number {
  return Math.sqrt(x * x + y * y);
}
