const STOP = new Set(['the', 'a', 'an', 'and', 'or', 'of']);

export function tokenize(s: string): string[] {
  return s.toLowerCase().split(/[^a-z0-9']+/).filter(w => w.length > 0);
}

export function contentWords(s: string): string[] {
  return tokenize(s).filter(w => !STOP.has(w));
}
