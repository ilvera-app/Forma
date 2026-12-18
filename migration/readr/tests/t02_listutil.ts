// list helpers
export function chunk(arr: number[], size: number): number[][] {
  if (!(size >= 1)) throw new RangeError('size must be at least 1');
  const n = Math.floor(size);
  const out: number[][] = [];
  for (let i = 0; i < arr.length; i += n) out.push(arr.slice(i, i + n));
  return out;
}

export function uniq(arr: number[]): number[] {
  const seen = new Set<number>();
  const out: number[] = [];
  for (const x of arr) if (!seen.has(x)) { seen.add(x); out.push(x); }
  return out;
}

export function flatten(arrs: number[][]): number[] {
  return arrs.reduce((acc, a) => acc.concat(a), [] as number[]);
}

export function sum(arr: number[]): number {
  let s = 0;
  for (const x of arr) s += x;
  return s;
}

export function last(arr: string[]): string | undefined {
  return arr.length ? arr[arr.length - 1] : undefined;
}

export function zip(a: number[], b: string[]): [number, string][] {
  const n = Math.min(a.length, b.length);
  const out: [number, string][] = [];
  for (let i = 0; i < n; i++) out.push([a[i], b[i]]);
  return out;
}
