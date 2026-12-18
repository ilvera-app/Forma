// text and UTF-16: the JavaScript behaviour itself, including its surprises
export function reverseUnits(s: string): string { return s.split('').reverse().join(''); }
export function reverseCodePoints(s: string): string { return Array.from(s).reverse().join(''); }
export function countCodePoints(s: string): number { return [...s].length; }
export function firstUnit(s: string): string { return s[0] ?? ''; }
export function codeAt(s: string, i: number): number { return s.charCodeAt(i); }
export function codePointAtSafe(s: string, i: number): number { const c = s.codePointAt(i); return c === undefined ? -1 : c; }
export function initials(s: string): string {
  return s.split(/\s+/).filter(w => w.length > 0).map(w => String.fromCodePoint(w.codePointAt(0)!)).join('').toUpperCase();
}
