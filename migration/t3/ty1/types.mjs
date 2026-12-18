// ty1 type terms (JSON): 'num' 'bool' 'str' 'undef' 'null' 'nil' 'fn' 'regex' 'other:X' '?' (unknown, e.g. empty array element)
// {vec:T} {opt:T} {rec:{k:T}} {union:[T...]}
export function tyOf(v, d = 0) {
  if (v === undefined) return 'undef'; if (v === null) return 'null';
  const t = typeof v;
  if (t === 'number') return 'num'; if (t === 'string') return 'str'; if (t === 'boolean') return 'bool'; if (t === 'function') return 'fn'; if (t === 'bigint') return 'other:bigint';
  if (v instanceof RegExp) return 'regex';
  if (Array.isArray(v)) { let e = '?'; for (const x of v.slice(0, 10)) e = join(e, d > 3 ? 'other:deep' : tyOf(x, d + 1)); return { vec: e }; }
  const p = Object.getPrototypeOf(v);
  if (p === Object.prototype || p === null) { if (d > 3) return 'other:deep'; const r = {}; for (const k of Object.keys(v)) r[k] = tyOf(v[k], d + 1); return { rec: r }; }
  return 'other:' + (v.constructor && v.constructor.name || 'obj');
}
const key = (t) => JSON.stringify(t);
export function join(a, b) {
  if (a === b) return a; if (a === '?') return b; if (b === '?') return a;
  if (key(a) === key(b)) return a;
  const nilA = a === 'undef' || a === 'null' || a === 'nil', nilB = b === 'undef' || b === 'null' || b === 'nil';
  if (nilA && nilB) return a === b ? a : 'nil';
  if (nilA) return b.opt ? b : { opt: b };
  if (nilB) return a.opt ? a : { opt: a };
  if (a.opt || b.opt) { const x = a.opt || a, y = b.opt || b; return { opt: join(x, y) }; }
  if (a.vec && b.vec) return { vec: join(a.vec, b.vec) };
  if (a.rec && b.rec) { const r = {}; for (const k of new Set([...Object.keys(a.rec), ...Object.keys(b.rec)])) { const x = a.rec[k], y = b.rec[k]; r[k] = x === undefined ? join('undef', y) : y === undefined ? join(x, 'undef') : join(x, y); } return { rec: r }; }
  const alts = []; for (const t of [a, b]) for (const u of (t.union || [t])) if (!alts.some(z => key(z) === key(u))) alts.push(u);
  alts.sort((x, y) => key(x) < key(y) ? -1 : 1); return { union: alts };
}
export const show = (t) => typeof t === 'string' ? t : t.vec ? 'Vec<' + show(t.vec) + '>' : t.opt ? 'Option<' + show(t.opt) + '>' : t.rec ? '{' + Object.entries(t.rec).map(([k, v]) => k + ':' + show(v)).join(',') + '}' : '(' + t.union.map(show).join('|') + ')';
// does a value conform to a type term? (used to check the library's own recorded calls against the inferred domain)
export function conforms(v, t) {
  if (t === '?') return true;
  if (typeof t === 'string') { if (t === 'nil') return v == null; if (t.startsWith('other:')) return tyOf(v).startsWith('other:'); return tyOf(v) === t; }
  if (t.opt) return v == null || conforms(v, t.opt);
  if (t.vec) return Array.isArray(v) && v.every(x => conforms(x, t.vec));
  if (t.rec) { if (v === null || typeof v !== 'object' || Array.isArray(v)) return false; for (const k of Object.keys(v)) if (!(k in t.rec)) return false; for (const [k, ft] of Object.entries(t.rec)) { if (k in v) { if (!conforms(v[k], ft)) return false; } else if (!(ft.opt || ft === 'undef' || ft === 'nil')) return false; } return true; }
  if (t.union) return t.union.some(u => conforms(v, u));
  return false;
}
