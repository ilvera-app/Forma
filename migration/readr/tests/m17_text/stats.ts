import { contentWords, tokenize } from './words';

export function wordCount(s: string): number {
  return tokenize(s).length;
}

export function topWord(s: string): string | null {
  const counts = new Map<string, number>();
  for (const w of contentWords(s)) counts.set(w, (counts.get(w) || 0) + 1);
  let best: string | null = null, bestN = 0;
  for (const [w, n] of counts) if (n > bestN || (n === bestN && best !== null && w < best)) { best = w; bestN = n; }
  return best;
}

export function longestWord(s: string): string {
  let best = '';
  for (const w of tokenize(s)) if (w.length > best.length) best = w;
  return best;
}
