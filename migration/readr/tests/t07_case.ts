// identifier case conversions
const UPPER = /[A-Z]/;

function words(s: string): string[] {
  const out: string[] = [];
  let cur = '';
  for (const c of s) {
    if (c === '_' || c === '-' || c === ' ') { if (cur) out.push(cur); cur = ''; }
    else if (UPPER.test(c) && cur && !UPPER.test(cur[cur.length - 1])) { out.push(cur); cur = c; }
    else cur += c;
  }
  if (cur) out.push(cur);
  return out;
}

export function toSnake(s: string): string { return words(s).map(w => w.toLowerCase()).join('_'); }
export function toKebab(s: string): string { return words(s).map(w => w.toLowerCase()).join('-'); }
export function toCamel(s: string): string {
  return words(s).map((w, i) => i === 0 ? w.toLowerCase() : w.charAt(0).toUpperCase() + w.slice(1).toLowerCase()).join('');
}
