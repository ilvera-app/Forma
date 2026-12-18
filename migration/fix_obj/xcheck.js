'use strict';
// A (interpreter) vs B (printed JS run by node) on random typed programs.
const L = require('./lang.js');
const N = 'num', S = 'str', B = 'bool'; const { isL, isR, isD, isO, genVal, rng, tk } = L;
const REC = { r: { a: N, b: S, c: { o: N } } };
const LS = { l: { r: { a: N, b: S } } };
const TYPES = [N, S, B, { l: N }, { l: S }, REC, { d: N }, { o: N }, { o: S }, LS];
function g(T, env, d, r) {
  const pick = a => a[Math.floor(r() * a.length)];
  const vars = Object.keys(env).filter(k => tk(env[k]) === tk(T));
  if (d <= 0 || r() < 0.15) {
    if (vars.length && r() < 0.7) return ['var', pick(vars)];
    if (T === N) return ['lit', pick([0, 1, 2, -1, 0.5, 3, 10, -0, NaN])]; if (T === S) return ['lit', pick(['', ' ', 'a', ',', 'ab'])]; if (T === B) return ['lit', r() < .5];
    if (isO(T)) return ['undef', T.o]; if (isL(T)) return ['list', T.l, ...Array.from({ length: Math.floor(r() * 3) }, () => g(T.l, env, 0, r))];
    if (isR(T)) return ['rec', Object.entries(T.r).map(([f, t]) => [f, g(t, env, 0, r)])];
    if (isD(T)) return ['dset', ['var', 'dN'], ['lit', 'a'], ['lit', 1]];
  }
  const D = d - 1; const rec = (t) => g(t, env, D, r);
  const cands = []; const add = f => cands.push(f);
  if (vars.length) add(() => ['var', pick(vars)]);
  for (const k of Object.keys(env)) { const et = env[k]; const rt = isR(et) ? et : isO(et) && isR(et.o) ? et.o : null; if (!rt) continue;
    for (const f of Object.keys(rt.r)) { const ft = rt.r[f];
      if (isR(et) && tk(ft) === tk(T)) add(() => ['get', ['var', k], f]);
      if (isO(et) && tk(isO(ft) ? ft : { o: ft }) === tk(T)) add(() => ['getq', ['var', k], f]); } }
  if (T === N) { for (const o of ['add', 'sub', 'mul', 'div', 'mod', 'min', 'max']) add(() => [o, rec(N), rec(N)]); for (const o of ['neg', 'floor', 'abs', 'round']) add(() => [o, rec(N)]);
    add(() => ['slen', rec(S)]); add(() => ['llen', rec({ l: N })]); add(() => ['sindex', rec(S), rec(S)]); add(() => ['tonum', rec(S)]); add(() => ['lindex', rec({ l: N }), rec(N)]); add(() => ['llen', ['dkeys', rec({ d: N })]]);
    add(() => ['dflt', rec({ o: N }), rec(N)]); add(() => ['llen', ['map', rec(LS), 'q' + d, ['get', ['var', 'q' + d], 'b']]]); }
  if (T === S) { add(() => ['cat', rec(S), rec(S)]); for (const o of ['upper', 'lower', 'trim']) add(() => [o, rec(S)]); add(() => ['slice', rec(S), rec(N), rec(N)]); add(() => ['sat', rec(S), rec(N)]); add(() => ['slice1', rec(S), rec(N)]);
    add(() => ['tostr', rec(N)]); add(() => ['join', rec({ l: S }), rec(S)]); add(() => ['padStart', rec(S), ['lit', Math.floor(r() * 8)], rec(S)]); add(() => ['repeat', rec(S), ['lit', Math.floor(r() * 4)]]); add(() => ['dflt', rec({ o: S }), rec(S)]); }
  if (T === B) { add(() => ['lt', rec(N), rec(N)]); add(() => ['le', rec(S), rec(S)]); add(() => ['eq', rec(N), rec(N)]); add(() => ['eq', rec(S), rec(S)]); add(() => ['eq', rec({ o: N }), rec({ o: N })]); add(() => ['not', rec(B)]); add(() => ['and', rec(B), rec(B)]); add(() => ['or', rec(B), rec(B)]);
    for (const o of ['includes', 'startsWith', 'endsWith']) add(() => [o, rec(S), rec(S)]); add(() => ['isundef', rec({ o: N })]); add(() => ['isundef', rec({ o: S })]); add(() => ['lincl', rec({ l: N }), rec(N)]); add(() => ['lincl', rec({ l: S }), rec(S)]);
    add(() => ['dhas', rec({ d: N }), rec(S)]); add(() => ['has', rec(REC), 'c']);
    const et = pick([N, S]); add(() => [pick(['some', 'every']), rec({ l: et }), 'z' + d, g(B, { ...env, ['z' + d]: et }, D, r)]); }
  add(() => ['if', rec(B), rec(T), rec(T)]);
  if (isL(T)) { add(() => ['lcat', rec(T), rec(T)]); add(() => ['reverse', rec(T)]); add(() => ['lslice1', rec(T), rec(N)]); add(() => ['lslice', rec(T), rec(N), rec(N)]); if (T.l === S) { add(() => ['split', rec(S), rec(S)]); add(() => ['dkeys', rec({ d: N })]); }
    const et = pick([N, S]); const lt = { l: et }; const x = 'x' + d; add(() => ['map', rec(lt), x, g(T.l, { ...env, [x]: et }, D, r)]); add(() => ['filter', rec(T), x, g(B, { ...env, [x]: T.l }, D, r)]);
    add(() => ['list', T.l, rec(T.l), rec(T.l)]); }
  if (isO(T)) { add(() => ['lat', rec({ l: T.o }), rec(N)]); add(() => ['undef', T.o]); if (T.o === N) add(() => ['dget', rec({ d: N }), rec(S)]); add(() => ['find', rec({ l: T.o }), 'y' + d, g(B, { ...env, ['y' + d]: T.o }, D, r)]); }
  if (tk(T) === tk(REC)) { add(() => ['with', rec(T), 'a', rec(N)]); add(() => ['with', rec(T), 'c', rec({ o: N })]); add(() => ['rec', [['a', rec(N)], ['b', rec(S)], ['c', rec({ o: N })]]]); }
  if (isD(T)) add(() => ['dset', rec(T), rec(S), rec(N)]);
  return pick(cands)();
}
const ENV = { n: N, m: N, s: S, t: S, p: B, ln: { l: N }, lsx: { l: S }, rec: REC, rO: { o: { r: { a: { o: N }, b: S } } }, dN: { d: N }, on: { o: N }, os: { o: S }, ls: LS };
function run(count, seed, loose) {
  const r = rng(seed); let ok = 0, ill = 0, err = 0, tot = 0; const examples = []; const params = Object.keys(ENV);
  for (let i = 0; i < count; i++) {
    const T = TYPES[Math.floor(r() * TYPES.length)];
    const e = g(T, ENV, 1 + Math.floor(r() * 3), r);
    const ty = L.typeOf(e, ENV); if (!ty || tk(ty) !== tk(T)) { ill++; continue; }
    let f; try { f = L.compileB(params, e); } catch (x) { console.log('COMPILE FAIL', JSON.stringify(e), x.message); err++; continue; }
    for (let k = 0; k < 20; k++) {
      const env = {}; for (const p of params) env[p] = genVal(ENV[p], r, 0.3);
      let a, b, ea = 0, eb = 0;
      try { a = L.evalA(e, env); } catch (x) { ea = 1; } try { b = f(...params.map(p => env[p])); } catch (x) { eb = 1; }
      const cmp = loose ? (typeof a === 'number' && typeof b === 'number' ? a == b : L.same(a, b)) : L.same(a, b);
      tot++; if (ea !== eb || (!ea && !cmp)) { err++; if (examples.length < 5) examples.push([L.toJS(e), a, b]); } else ok++;
    }
  }
  return { programs: count, ill, cases: tot, ok, mismatch: err, examples };
}
module.exports = { run, ENV, g, TYPES };
if (require.main === module) {
  const n = +process.argv[2] || 3000, seed = +process.argv[3] || 1;
  const t = Date.now(); const R = run(n, seed); console.log('A-vs-B', JSON.stringify({ ...R, examples: R.examples.slice(0, 3).map(x => [x[0], String(x[1]), String(x[2])]) }), (Date.now() - t) + 'ms');
  const C = run(n, seed, true); console.log('control (loose compare ==): mismatches', C.mismatch, '(0 here means control has no bite; must see >0 only if loose differs)');
}
