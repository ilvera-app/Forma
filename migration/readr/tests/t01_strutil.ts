// string helpers: exported functions use internal helpers and module constants
const SEP = '-';
const SMALL_WORDS = ['a', 'an', 'the', 'of'];

function isWordChar(c: string): boolean {
  return /[A-Za-z0-9]/.test(c);
}

export function slugify(s: string): string {
  let out = '';
  let lastSep = true;
  for (const c of s.toLowerCase()) {
    if (isWordChar(c)) { out += c; lastSep = false; }
    else if (!lastSep) { out += SEP; lastSep = true; }
  }
  return out.endsWith(SEP) ? out.slice(0, -1) : out;
}

export function capitalize(s: string): string {
  if (s.length === 0) return s;
  return s.charAt(0).toUpperCase() + s.slice(1);
}

export function titleCase(s: string): string {
  return s.split(' ').map((w, i) => (i > 0 && SMALL_WORDS.includes(w.toLowerCase())) ? w.toLowerCase() : capitalize(w)).join(' ');
}

export function truncate(s: string, max: number): string {
  if (s.length <= max) return s;
  if (max < 3) return '.'.repeat(Math.max(0, max));
  return s.slice(0, max - 3) + '...';
}
