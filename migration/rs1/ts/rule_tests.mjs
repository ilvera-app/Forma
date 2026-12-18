// Exhaustive-grid check of every expression rule shape (plain JS, real runtime). A rule passes if lhs and rhs give the same
// value (Object.is, so NaN and -0 count) or the same thrown error name on every grid point that meets its side condition.
const G = [undefined, null, true, false, 0, -0, 1, -1, 2, 0.5, NaN, Infinity, -Infinity, 2 ** 31, 2 ** 31 - 1, 123456, -(2 ** 31), 2 ** 32 + 1, 1e21, 5e-324, '', ' ', '\t', 'x', '0', '1', 'NaN', 'abc', 10n, 0n, [], [0], [1, 2], {}, { a: 1 }, () => 1, new Date(0), /a/g, Symbol.iterator];
const same = (a, b) => (a.e || b.e) ? (a.e && b.e && a.e === b.e) : Object.is(a.v, b.v);
const run = (f, ...a) => { try { return { v: f(...a) }; } catch (e) { return { e: e && e.constructor && e.constructor.name }; } };
const isNum = (x) => typeof x === 'number'; const isInt32 = (x) => typeof x === 'number' && Number.isInteger(x) && Math.abs(x) < 2 ** 31 && !Object.is(x, -0);
const prim = (x) => x === null || (typeof x !== 'object' && typeof x !== 'function');
const lits = [undefined, null, true, false, 0, -0, 1, 'x', '', ' ', 2.5, Infinity];   // literal primitives (not NaN)
const T = [];
const add = (id, f1, f2, cond = () => true, arity = 1) => T.push({ id, f1, f2, cond, arity });
add('not-eq seq', x => !(x === 1), x => x !== 1); add('not-eq leq', x => !(x == null), x => x != null); add('not-eq leq2', (x, y) => !(x == y), (x, y) => x != y, () => true, 2);
add('not-not-bool', x => !!(x === 1), x => (x === 1));
add('de-morgan and', (x, y) => !(x && y), (x, y) => !x || !y, () => true, 2); add('de-morgan or', (x, y) => !(x || y), (x, y) => !x && !y, () => true, 2);
add('cond false/true', (x) => x ? false : true, x => !x); add('cond true/false', (x) => x ? true : false, x => !!x);
add('cond c?c:b', (x, y) => x ? x : y, (x, y) => x || y, () => true, 2); add('cond c?a:c', (x, y) => x ? y : x, (x, y) => x && y, () => true, 2);
add('and-same', x => x && x, x => x); add('or-same', x => x || x, x => x);
add('mul1', x => x * 1, x => x, isNum); add('div1', x => x / 1, x => x, isNum); add('sub0', x => x - 0, x => x, isNum);
add('add0 int', x => x + 0, x => x, isInt32); add('bor0 int', x => x | 0, x => x, isInt32); add('shr0 int', x => x >> 0, x => x, isInt32); add('bxor0 int', x => x ^ 0, x => x, isInt32);
add('neg neg', x => -(-x), x => x, isNum);
add('nullish ||', x => x === undefined || x === null, x => x == null); add('nullish &&', x => x !== undefined && x !== null, x => x != null); add('nullish ||rev', x => x === null || x === undefined, x => x == null);
for (const [a, b, c] of [[' ', '\t', 'x'], [0, 1, 2.5], [true, null, 'x'], [undefined, '', -0]]) {
  add(`membership or ${JSON.stringify([a, b, c])}`, x => x === a || x === b || x === c, x => [a, b, c].includes(x));
  add(`membership and ${JSON.stringify([a, b, c])}`, x => x !== a && x !== b && x !== c, x => ![a, b, c].includes(x));
}
add('compound x=x+y', (x, y) => { let t = x; t = t + y; return t; }, (x, y) => { let t = x; t += y; return t; }, () => true, 2);
add('compound x=x-y', (x, y) => { let t = x; t = t - y; return t; }, (x, y) => { let t = x; t -= y; return t; }, () => true, 2);
add('if-return-to-cond', (c, a, b) => { if (c) return a; else return b; }, (c, a, b) => c ? a : b, () => true, 3);
add('if-assign-to-cond', (c, a, b) => { let x; if (c) x = a; else x = b; return x; }, (c, a, b) => { let x = c ? a : b; return x; }, () => true, 3);
add('guard-return', (c, a, b) => { if (c) return a; return b; }, (c, a, b) => c ? a : b, () => true, 3);
let bad = 0, checks = 0;
for (const t of T) {
  const idx = [...Array(t.arity).keys()]; let n = 0;
  const loop = (pre) => { if (pre.length === t.arity) { if (!t.cond(...pre)) return; n++; checks++; const a = run(t.f1, ...pre), b = run(t.f2, ...pre); if (!same(a, b)) { bad++; console.log('FAIL', t.id, pre.map(String), a, b); } return; } for (const g of G) loop([...pre, g]); };
  loop([]);
  console.log((t.id + ' ').padEnd(34, '.'), n, 'points');
}
// negative control: a wrong rule must be caught
const wrong = { f1: x => x * 1, f2: x => x }; let caught = 0; for (const g of G) if (!same(run(wrong.f1, g), run(wrong.f2, g))) caught++;
console.log('negative control (x*1 -> x without number fact) caught on', caught, 'points; total checks', checks, 'FAILS', bad);
process.exit(bad ? 1 : 0);
