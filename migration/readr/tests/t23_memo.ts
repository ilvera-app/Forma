// a cache inside the module: answers never depend on earlier calls, so this IS pure behaviour (must be recorded)
const cache = new Map<number, number>();

function fibRaw(n: number): number {
  if (n < 2) return n;
  return fib(n - 1) + fib(n - 2);
}

export function fib(n: number): number {
  if (!Number.isInteger(n) || n < 0 || n > 90) return NaN;
  const hit = cache.get(n);
  if (hit !== undefined) return hit;
  const v = fibRaw(n);
  cache.set(n, v);
  return v;
}

export const MAX_FIB = 90;
