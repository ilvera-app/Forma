// tuples and pairs
export function minMax(a: number[]): [number, number] {
  let lo = Infinity, hi = -Infinity;
  for (const x of a) { if (x < lo) lo = x; if (x > hi) hi = x; }
  return [lo, hi];
}

export function swap(p: [string, number]): [number, string] {
  return [p[1], p[0]];
}

export function splitAt(s: string, i: number): [string, string] {
  return [s.slice(0, i), s.slice(i)];
}

export function partition(a: number[], pivot: number): [number[], number[]] {
  const lo: number[] = [], hi: number[] = [];
  for (const x of a) (x < pivot ? lo : hi).push(x);
  return [lo, hi];
}
