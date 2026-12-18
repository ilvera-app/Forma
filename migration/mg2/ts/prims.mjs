// r7/prims.mjs: the REAL RUNTIME's primitives (node). Each is a thin CALL of the runtime itself (no re-implementation).
// type letters: n=num s=str b=bool; L<E>, LL<E> lists; E = element type (num|str) for generic ones.
export const P = [];
const add = (name, args, ret, call, o = {}) => P.push({ name, args, ret, call, ...o });
// ---- String
add('s_slice', ['s', 'n', 'n'], 's', (s, a, b) => s.slice(a, b));
add('s_substring', ['s', 'n', 'n'], 's', (s, a, b) => s.substring(a, b));
add('s_trim', ['s'], 's', s => s.trim());
add('s_trimStart', ['s'], 's', s => s.trimStart());
add('s_trimEnd', ['s'], 's', s => s.trimEnd());
add('s_toUpperCase', ['s'], 's', s => s.toUpperCase());
add('s_toLowerCase', ['s'], 's', s => s.toLowerCase());
add('s_indexOf', ['s', 's'], 'n', (s, t) => s.indexOf(t));
add('s_lastIndexOf', ['s', 's'], 'n', (s, t) => s.lastIndexOf(t));
add('s_includes', ['s', 's'], 'b', (s, t) => s.includes(t));
add('s_startsWith', ['s', 's'], 'b', (s, t) => s.startsWith(t));
add('s_endsWith', ['s', 's'], 'b', (s, t) => s.endsWith(t));
add('s_split', ['s', 's'], 'L<s>', (s, t) => s.split(t));
add('s_replace', ['s', 's', 's'], 's', (s, a, b) => s.replace(a, b));
add('s_replaceAll', ['s', 's', 's'], 's', (s, a, b) => s.replaceAll(a, b));
add('s_padStart', ['s', 'n', 's'], 's', (s, n, f) => s.padStart(n, f));
add('s_padEnd', ['s', 'n', 's'], 's', (s, n, f) => s.padEnd(n, f));
add('s_repeat', ['s', 'n'], 's', (s, n) => s.repeat(n));
add('s_charAt', ['s', 'n'], 's', (s, i) => s.charAt(i));
add('s_charCodeAt', ['s', 'n'], 'n', (s, i) => s.charCodeAt(i));
// ---- Array (E = num | str)
for (const E of ['n', 's']) {
  const sfx = ':' + E, L = 'L<' + E + '>';
  add('a_slice' + sfx, [L, 'n', 'n'], L, (l, a, b) => l.slice(a, b));
  add('a_concat' + sfx, [L, L], L, (l, m) => l.concat(m));
  add('a_indexOf' + sfx, [L, E], 'n', (l, x) => l.indexOf(x));
  add('a_includes' + sfx, [L, E], 'b', (l, x) => l.includes(x));
  add('a_join' + sfx, [L, 's'], 's', (l, sep) => l.join(sep));
  add('a_reverse' + sfx, [L], L, l => l.toReversed());
  add('a_sort' + sfx, [L], L, l => l.toSorted());
  add('a_at' + sfx, [L, 'n'], E, (l, i) => l.at(i), { partial: 'undefined when out of range' });
  add('a_flat' + sfx, ['L<' + L + '>'], L, l => l.flat(1));
  add('a_fill' + sfx, [L, E, 'n', 'n'], L, (l, v, a, b) => l.slice().fill(v, a, b));
}
// ---- Math
add('m_min', ['n', 'n'], 'n', (a, b) => Math.min(a, b));
add('m_max', ['n', 'n'], 'n', (a, b) => Math.max(a, b));
add('m_abs', ['n'], 'n', a => Math.abs(a));
add('m_round', ['n'], 'n', a => Math.round(a));
add('m_trunc', ['n'], 'n', a => Math.trunc(a));
add('m_sign', ['n'], 'n', a => Math.sign(a));
add('m_ceil', ['n'], 'n', a => Math.ceil(a));
add('m_floor', ['n'], 'n', a => Math.floor(a), { novocab: 'same as the core idea floor' });
add('m_pow', ['n', 'n'], 'n', (a, b) => Math.pow(a, b));
add('m_sqrt', ['n'], 'n', a => Math.sqrt(a));
// ---- Number
add('n_isInteger', ['n'], 'b', a => Number.isInteger(a));
add('n_isFinite', ['n'], 'b', a => Number.isFinite(a));
add('n_isNaN', ['n'], 'b', a => Number.isNaN(a));
// ---- Object (plain records; record arg type 'R')
add('o_keys', ['R'], 'L<s>', o => Object.keys(o));
add('o_values', ['R'], 'L<?>', o => Object.values(o));
add('o_entries', ['R'], 'LL<?>', o => Object.entries(o), { novocab: 'result [string, value] pairs are mixed lists: no core type' });
export const byName = Object.fromEntries(P.map(p => [p.name, p]));
export const base = n => n.split(':')[0];
