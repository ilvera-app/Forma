// searching
export function binarySearch(sorted: number[], x: number): number {
  let lo = 0, hi = sorted.length - 1;
  while (lo <= hi) {
    const mid = (lo + hi) >>> 1;
    if (sorted[mid] === x) return mid;
    if (sorted[mid] < x) lo = mid + 1; else hi = mid - 1;
  }
  return -1;
}

export function countOccurrences(s: string, sub: string): number {
  if (sub.length === 0) return 0;
  let n = 0, i = 0;
  while ((i = s.indexOf(sub, i)) !== -1) { n++; i += sub.length; }
  return n;
}

export function lastIndexOfAny(s: string, chars: string): number {
  for (let i = s.length - 1; i >= 0; i--) if (chars.includes(s[i])) return i;
  return -1;
}

export function startsWithAny(s: string, prefixes: string[]): boolean {
  return prefixes.some(p => s.startsWith(p));
}
