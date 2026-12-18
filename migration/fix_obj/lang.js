'use strict';
// fix_obj/lang.js : core set + general records/dicts/optional + property access + common built-in methods.
// Values are plain JS values. Types: 'num','str','bool',{l:T},{r:{f:T}},{d:T},{o:T}(T or undefined).
const tk = t => JSON.stringify(t);
const isL = t => t && typeof t === 'object' && 'l' in t, isR = t => t && typeof t === 'object' && 'r' in t,
  isD = t => t && typeof t === 'object' && 'd' in t, isO = t => t && typeof t === 'object' && 'o' in t;
const eqT = (a, b) => tk(a) === tk(b);
function same(a, b) {
  if (typeof a === 'number' && typeof b === 'number') return Object.is(a, b);
  if (typeof a !== typeof b) return false;
  if (a === undefined) return true;
  if (Array.isArray(a)) { if (!Array.isArray(b) || a.length !== b.length) return false; for (let i = 0; i < a.length; i++) if (!same(a[i], b[i])) return false; return true; }
  if (a && typeof a === 'object') {
    if (!b || Array.isArray(b)) return false;
    const ka = Object.keys(a).sort(), kb = Object.keys(b).sort();
    if (ka.length !== kb.length) return false;
    for (let i = 0; i < ka.length; i++) if (ka[i] !== kb[i] || !same(a[ka[i]], b[ka[i]])) return false;
    return true;
  }
  return a === b;
}
const U = undefined;
const hasOwn = (o, k) => Object.prototype.hasOwnProperty.call(o, k);
// hand-written (independent of JS builtins) versions for some methods
function hSlice(s, i, j) {
  const n = s.length; const f = v => Number.isNaN(v) ? 0 : Math.trunc(v);
  let a = f(i), b = f(j); if (a < 0) a = Math.max(n + a, 0); else a = Math.min(a, n); if (b < 0) b = Math.max(n + b, 0); else b = Math.min(b, n);
  let r = ''; for (let k = a; k < b; k++) r += s[k]; return r;
}
function hIndexOf(s, t) { for (let i = 0; i + t.length <= s.length; i++) { let ok = true; for (let k = 0; k < t.length; k++) if (s[i + k] !== t[k]) { ok = false; break; } if (ok) return i; } return -1; }
function hSplit(s, sep) { if (sep === '') return Array.from({ length: s.length }, (_, i) => s[i]); const out = []; let cur = 0, i; while ((i = hIndexOf(hSlice(s, cur, s.length), sep)) >= 0) { out.push(hSlice(s, cur, cur + i)); cur += i + sep.length; } out.push(hSlice(s, cur, s.length)); return out; }
function hJoin(l, sep) { let r = ''; for (let i = 0; i < l.length; i++) { if (i) r += sep; r += l[i]; } return r; }
function hTrim(s) { const ws = c => ' \t\n\v\f\r\u00a0\u1680\u2028\u2029\u202f\u205f\u3000\ufeff'.includes(c) || (c >= '\u2000' && c <= '\u200a'); let a = 0, b = s.length; while (a < b && ws(s[a])) a++; while (b > a && ws(s[b - 1])) b--; return hSlice(s, a, b); }
function hPad(s, n, c) { n = Number.isNaN(n) ? 0 : Math.trunc(n); if (n <= s.length || c === '') return s; let p = ''; while (p.length < n - s.length) p += c; return hSlice(p, 0, n - s.length) + s; }
function hRepeat(s, n) { if (!(n >= 0) || n === Infinity || n > 1000) throw new RangeError('rep'); n = Math.trunc(n); let r = ''; for (let i = 0; i < n; i++) r += s; return r; }
const lslice = (l, i, j) => { const n = l.length; const f = v => Number.isNaN(v) ? 0 : Math.trunc(v); let a = f(i), b = f(j); a = a < 0 ? Math.max(n + a, 0) : Math.min(a, n); b = b < 0 ? Math.max(n + b, 0) : Math.min(b, n); const r = []; for (let k = a; k < b; k++) r.push(l[k]); return r; };
const lindexOf = (l, x) => { for (let i = 0; i < l.length; i++) if (l[i] === x) return i; return -1; };

const N = 'num', S = 'str', B = 'bool';
const op = (n, sig, f, js) => ({ n, sig, f, js });
const num2 = (f, js) => op(2, a => eqT(a[0], N) && eqT(a[1], N) ? N : null, f, js);
const num1 = (f, js) => op(1, a => eqT(a[0], N) ? N : null, f, js);
const cmpT = a => eqT(a[0], a[1]) && (a[0] === N || a[0] === S) ? B : null;
const prim = t => t === N || t === S || t === B;
const OPS = {
  add: num2((a, b) => a + b, a => `(${a[0]} + ${a[1]})`), sub: num2((a, b) => a - b, a => `(${a[0]} - ${a[1]})`),
  mul: num2((a, b) => a * b, a => `(${a[0]} * ${a[1]})`), div: num2((a, b) => a / b, a => `(${a[0]} / ${a[1]})`),
  mod: num2((a, b) => a % b, a => `(${a[0]} % ${a[1]})`), min: num2((a, b) => Math.min(a, b), a => `Math.min(${a[0]}, ${a[1]})`),
  max: num2((a, b) => Math.max(a, b), a => `Math.max(${a[0]}, ${a[1]})`),
  neg: num1(a => -a, a => `(-${a[0]})`), floor: num1(Math.floor, a => `Math.floor(${a[0]})`), abs: num1(Math.abs, a => `Math.abs(${a[0]})`), round: num1(Math.round, a => `Math.round(${a[0]})`),
  tostr: op(1, a => eqT(a[0], N) ? S : null, x => String(x), a => `String(${a[0]})`),
  tonum: op(1, a => eqT(a[0], S) ? N : null, x => Number(x), a => `Number(${a[0]})`),
  lt: op(2, cmpT, (a, b) => a < b, a => `(${a[0]} < ${a[1]})`),
  le: op(2, cmpT, (a, b) => a <= b, a => `(${a[0]} <= ${a[1]})`),
  eq: op(2, a => eqT(a[0], a[1]) && (prim(a[0]) || isO(a[0]) && prim(a[0].o)) ? B : null, (a, b) => a === b, a => `(${a[0]} === ${a[1]})`),
  not: op(1, a => a[0] === B ? B : null, a => !a, a => `(!${a[0]})`),
  and: op(2, a => a[0] === B && a[1] === B ? B : null, (a, b) => a && b, a => `(${a[0]} && ${a[1]})`),
  or: op(2, a => a[0] === B && a[1] === B ? B : null, (a, b) => a || b, a => `(${a[0]} || ${a[1]})`),
  if: op(3, a => a[0] === B && eqT(a[1], a[2]) ? a[1] : null, (c, a, b) => c ? a : b, a => `(${a[0]} ? ${a[1]} : ${a[2]})`),
  cat: op(2, a => a[0] === S && a[1] === S ? S : null, (a, b) => a + b, a => `(${a[0]} + ${a[1]})`),
  slen: op(1, a => a[0] === S ? N : null, s => s.length, a => `${a[0]}.length`),
  slice: op(3, a => a[0] === S && a[1] === N && a[2] === N ? S : null, hSlice, a => `${a[0]}.slice(${a[1]}, ${a[2]})`),
  sat: op(2, a => a[0] === S && a[1] === N ? S : null, (s, i) => { i = Number.isNaN(i) ? 0 : Math.trunc(i); return i >= 0 && i < s.length ? s[i] : ''; }, a => `${a[0]}.charAt(${a[1]})`),
  includes: op(2, a => a[0] === S && a[1] === S ? B : null, (s, t) => hIndexOf(s, t) >= 0, a => `${a[0]}.includes(${a[1]})`),
  startsWith: op(2, a => a[0] === S && a[1] === S ? B : null, (s, t) => hSlice(s, 0, t.length) === t, a => `${a[0]}.startsWith(${a[1]})`),
  endsWith: op(2, a => a[0] === S && a[1] === S ? B : null, (s, t) => t.length <= s.length && hSlice(s, s.length - t.length, s.length) === t, a => `${a[0]}.endsWith(${a[1]})`),
  upper: op(1, a => a[0] === S ? S : null, s => s.toUpperCase(), a => `${a[0]}.toUpperCase()`),
  lower: op(1, a => a[0] === S ? S : null, s => s.toLowerCase(), a => `${a[0]}.toLowerCase()`),
  trim: op(1, a => a[0] === S ? S : null, hTrim, a => `${a[0]}.trim()`),
  sindex: op(2, a => a[0] === S && a[1] === S ? N : null, hIndexOf, a => `${a[0]}.indexOf(${a[1]})`),
  split: op(2, a => a[0] === S && a[1] === S ? { l: S } : null, hSplit, a => `${a[0]}.split(${a[1]})`),
  join: op(2, a => isL(a[0]) && a[0].l === S && a[1] === S ? S : null, hJoin, a => `${a[0]}.join(${a[1]})`),
  padStart: op(3, a => a[0] === S && a[1] === N && a[2] === S ? S : null, hPad, a => `${a[0]}.padStart(${a[1]}, ${a[2]})`),
  slice1: op(2, a => a[0] === S && a[1] === N ? S : null, (s, i) => hSlice(s, i, s.length), a => `${a[0]}.slice(${a[1]})`),
  lslice1: op(2, a => isL(a[0]) && a[1] === N ? a[0] : null, (l, i) => lslice(l, i, l.length), a => `${a[0]}.slice(${a[1]})`),
  repeat: op(2, a => a[0] === S && a[1] === N ? S : null, hRepeat, a => `${a[0]}.repeat(${a[1]})`),
  llen: op(1, a => isL(a[0]) ? N : null, l => l.length, a => `${a[0]}.length`),
  lat: op(2, a => isL(a[0]) && a[1] === N ? { o: a[0].l } : null, (l, i) => Number.isInteger(i) && i >= 0 && i < l.length ? l[i] : U, a => `${a[0]}[${a[1]}]`),
  lcat: op(2, a => isL(a[0]) && eqT(a[0], a[1]) ? a[0] : null, (a, b) => a.concat(b), a => `${a[0]}.concat(${a[1]})`),
  lslice: op(3, a => isL(a[0]) && a[1] === N && a[2] === N ? a[0] : null, lslice, a => `${a[0]}.slice(${a[1]}, ${a[2]})`),
  reverse: op(1, a => isL(a[0]) ? a[0] : null, l => { const r = []; for (let i = l.length - 1; i >= 0; i--) r.push(l[i]); return r; }, a => `[...${a[0]}].reverse()`),
  lincl: op(2, a => isL(a[0]) && eqT(a[0].l, a[1]) && prim(a[1]) ? B : null, (l, x) => { for (const y of l) if (y === x || (x !== x && y !== y)) return true; return false; }, a => `${a[0]}.includes(${a[1]})`),
  lindex: op(2, a => isL(a[0]) && eqT(a[0].l, a[1]) && prim(a[1]) ? N : null, lindexOf, a => `${a[0]}.indexOf(${a[1]})`),
  dflt: op(2, a => isO(a[0]) && eqT(a[0].o, a[1]) ? a[1] : null, (o, d) => o === U ? d : o, a => `(${a[0]} ?? ${a[1]})`),
  isundef: op(1, a => isO(a[0]) ? B : null, o => o === U, a => `(${a[0]} === undefined)`),
  dget: op(2, a => isD(a[0]) && a[1] === S ? { o: a[0].d } : null, (d, k) => hasOwn(d, k) ? d[k] : U, a => `(Object.hasOwn(${a[0]}, ${a[1]}) ? ${a[0]}[${a[1]}] : undefined)`),
  dhas: op(2, a => isD(a[0]) && a[1] === S ? B : null, (d, k) => hasOwn(d, k), a => `Object.hasOwn(${a[0]}, ${a[1]})`),
  dset: op(3, a => isD(a[0]) && a[1] === S && eqT(a[0].d, a[2]) ? a[0] : null, (d, k, v) => Object.defineProperty({ ...d }, k, { value: v, enumerable: true, writable: true, configurable: true }), a => `({...${a[0]}, [${a[1]}]: ${a[2]}})`),
  dkeys: op(1, a => isD(a[0]) ? { l: S } : null, d => Object.keys(d), a => `Object.keys(${a[0]})`),
};
const LAMBDA = new Set(['map', 'filter', 'some', 'every', 'find']);
function fieldT(rt, f) { return isR(rt) && hasOwn(rt.r, f) ? rt.r[f] : null; }
function typeOf(e, env) {
  const h = e[0];
  switch (h) {
    case 'lit': return typeof e[1] === 'number' ? N : typeof e[1] === 'string' ? S : B;
    case 'var': return env[e[1]] || null;
    case 'undef': return { o: e[1] };
    case 'list': return { l: e[1] };
    case 'rec': { const r = {}; for (const [f, x] of e[1]) { const t = typeOf(x, env); if (!t) return null; r[f] = t; } return { r }; }
    case 'get': { const t = typeOf(e[1], env); return t && fieldT(t, e[2]); }
    case 'getq': { const t = typeOf(e[1], env); if (!isO(t) || !isR(t.o)) return null; const ft = fieldT(t.o, e[2]); return ft ? (isO(ft) ? ft : { o: ft }) : null; }
    case 'with': { const t = typeOf(e[1], env), v = typeOf(e[3], env); if (!isR(t) || !v) return null; return { r: { ...t.r, [e[2]]: v } }; }
    case 'without': { const t = typeOf(e[1], env); if (!isR(t) || !hasOwn(t.r, e[2])) return null; const r = { ...t.r }; delete r[e[2]]; return { r }; }
    case 'has': { const t = typeOf(e[1], env); return isR(t) ? B : null; }
    case 'map': case 'filter': case 'some': case 'every': case 'find': {
      const lt = typeOf(e[1], env); if (!isL(lt)) return null; const bt = typeOf(e[3], { ...env, [e[2]]: lt.l }); if (!bt) return null;
      if (h === 'map') return { l: bt }; if (bt !== B) return null; return h === 'filter' ? lt : h === 'find' ? { o: lt.l } : B;
    }
    default: { const o = OPS[h]; if (!o) return null; const ts = []; for (let i = 1; i <= o.n; i++) { const t = typeOf(e[i], env); if (!t) return null; ts.push(t); } return o.sig(ts); }
  }
}
function evalA(e, env) {
  const h = e[0];
  switch (h) {
    case 'lit': return e[1];
    case 'var': return env[e[1]];
    case 'undef': return U;
    case 'list': return e.slice(2).map(x => evalA(x, env));
    case 'rec': { const r = {}; for (const [f, x] of e[1]) r[f] = evalA(x, env); return r; }
    case 'get': return evalA(e[1], env)[e[2]];
    case 'getq': { const r = evalA(e[1], env); return r === U ? U : r[e[2]]; }
    case 'with': { const r = evalA(e[1], env); const o = { ...r }; Object.defineProperty(o, e[2], { value: evalA(e[3], env), enumerable: true, writable: true, configurable: true }); return o; }
    case 'without': { const o = { ...evalA(e[1], env) }; delete o[e[2]]; return o; }
    case 'has': return hasOwn(evalA(e[1], env), e[2]);
    case 'map': case 'filter': case 'some': case 'every': case 'find': {
      const l = evalA(e[1], env); const res = [];
      const ev = x => evalA(e[3], { ...env, [e[2]]: x });
      if (h === 'map') { for (const x of l) res.push(ev(x)); return res; }
      if (h === 'filter') { for (const x of l) if (ev(x)) res.push(x); return res; }
      if (h === 'some') { for (const x of l) if (ev(x)) return true; return false; }
      if (h === 'every') { for (const x of l) if (!ev(x)) return false; return true; }
      for (const x of l) if (ev(x)) return x; return U;
    }
    default: { const o = OPS[h]; const a = []; for (let i = 1; i <= o.n; i++) a.push(evalA(e[i], env)); return o.f(...a); }
  }
}
const jsStr = s => JSON.stringify(s).replace(/\u2028/g, '\\u2028').replace(/\u2029/g, '\\u2029').replace(/[\ud800-\udfff]/g, c => '\\u' + c.charCodeAt(0).toString(16));
function numLit(v) { if (Object.is(v, -0)) return '(-0)'; if (v !== v) return 'NaN'; if (v === Infinity) return 'Infinity'; if (v === -Infinity) return '(-Infinity)'; return v < 0 ? `(${v})` : String(v); }
const kq = f => jsStr(f);
function toJS(e) {
  const h = e[0];
  switch (h) {
    case 'lit': return typeof e[1] === 'number' ? numLit(e[1]) : typeof e[1] === 'string' ? jsStr(e[1]) : String(e[1]);
    case 'var': return 'v_' + e[1];
    case 'undef': return 'undefined';
    case 'list': return '[' + e.slice(2).map(toJS).join(', ') + ']';
    case 'rec': return '({' + e[1].map(([f, x]) => `${kq(f)}: ${toJS(x)}`).join(', ') + '})';
    case 'get': return `${toJS(e[1])}[${kq(e[2])}]`;
    case 'getq': return `${toJS(e[1])}?.[${kq(e[2])}]`;
    case 'with': return `({...${toJS(e[1])}, [${kq(e[2])}]: ${toJS(e[3])}})`;
    case 'without': return `((({ [${kq(e[2])}]: _omit, ...rest }) => rest)(${toJS(e[1])}))`;
    case 'has': return `(${kq(e[2])} in ${toJS(e[1])})`;
    case 'map': case 'filter': case 'some': case 'every': case 'find': return `${toJS(e[1])}.${e[0]}((v_${e[2]}) => ${toJS(e[3])})`;
    default: { const o = OPS[h]; const a = []; for (let i = 1; i <= o.n; i++) a.push(toJS(e[i])); return o.js(a); }
  }
}
function compileB(params, body) { return new Function(...params.map(p => 'v_' + p), '"use strict"; return ' + toJS(body) + ';'); }
const size = e => { const h = e[0]; if (h === 'lit' || h === 'var' || h === 'undef') return 1; if (h === 'rec') return 1 + e[1].reduce((s, [, x]) => s + size(x), 0); if (h === 'list') return 1 + e.slice(2).reduce((s, x) => s + size(x), 0);
  if (['get', 'getq', 'without', 'has'].includes(h)) return 1 + size(e[1]); if (h === 'with') return 1 + size(e[1]) + size(e[3]);
  if (LAMBDA.has(h)) return 1 + size(e[1]) + size(e[3]); let s = 1; for (let i = 1; i <= OPS[h].n; i++) s += size(e[i]); return s; };

function rng(seed) { let a = seed >>> 0; return () => { a = (a + 0x6D2B79F5) >>> 0; let t = a; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; }; }
const EDGE_N = [0, -0, 1, -1, 2, 0.5, -0.5, 1.5, 10, 100, NaN, Infinity, -Infinity, 1e21, 2 ** 31, -(2 ** 31), 0.1, 255];
const EDGE_S = ['', ' ', 'a', 'A', 'ab', 'abc', 'Hello World', '  pad  ', 'a,b,c', 'a-b_c', '2024-03-05', '0', '-0', '1e3', 'NaN', '\u0000', '😀x', '\ud800', 'ÀÉ', '\t\n', 'toString', 'xxxxxxxxxxxx'];
const ALPH = 'abcab ,.-_/0129';
function genVal(t, r, edgeP = 0.25, depth = 0) {
  const p = (arr) => arr[Math.floor(r() * arr.length)];
  if (t === N) { if (r() < edgeP) return p(EDGE_N); const x = r(); return x < 0.6 ? Math.floor(r() * 21) - 5 : x < 0.8 ? Math.round((r() * 20 - 10) * 100) / 100 : Math.floor(r() * 2000) - 500; }
  if (t === S) { if (r() < edgeP) return p(EDGE_S); const n = Math.floor(r() * 8); let s = ''; for (let i = 0; i < n; i++) s += ALPH[Math.floor(r() * ALPH.length)]; return s; }
  if (t === B) return r() < 0.5;
  if (isL(t)) { const n = r() < 0.15 ? 0 : Math.floor(r() * (depth ? 4 : 6)); const a = []; for (let i = 0; i < n; i++) a.push(genVal(t.l, r, edgeP, depth + 1)); return a; }
  if (isO(t)) return r() < 0.35 ? U : genVal(t.o, r, edgeP, depth + 1);
  if (isR(t)) { const o = {}; for (const f of Object.keys(t.r)) { const ft = t.r[f]; if (isO(ft)) { if (r() < 0.4) continue; if (r() < 0.08) { o[f] = U; continue; } o[f] = genVal(ft.o, r, edgeP, depth + 1); } else o[f] = genVal(ft, r, edgeP, depth + 1); } return o; }
  if (isD(t)) { const n = r() < 0.2 ? 0 : Math.floor(r() * 4); const o = {}; const keys = ['a', 'b', 'c', 'x', '', 'key', 'toString', 'constructor', '1', 'foo bar']; for (let i = 0; i < n; i++) Object.defineProperty(o, p(keys), { value: genVal(t.d, r, edgeP, depth + 1), enumerable: true, writable: true, configurable: true }); return o; }
  throw new Error('gen ' + tk(t));
}
module.exports = { tk, isL, isR, isD, isO, eqT, same, OPS, LAMBDA, typeOf, evalA, toJS, compileB, size, rng, genVal, hasOwn, fieldT, EDGE_N, EDGE_S, hSlice, hSplit, hJoin, prim };
