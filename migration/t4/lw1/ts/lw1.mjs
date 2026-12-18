// LW1 evaluator: the reference meaning of the concept language (see ../LANGUAGE.md).
// Values are the real JS values; every runtime primitive is a call of the real runtime (black box, exact by construction).
// Control flow, scoping, closures, patterns, loops (break/continue/label), try/throw/finally are implemented HERE (these are the language, tested vs node).
export class HangError extends Error { constructor() { super('LW1 step cap'); this.name = 'HangError'; } }
export const ctx = { steps: 0, cap: 2_000_000, used: new Set(), trace: false };
const tick = () => { if (++ctx.steps > ctx.cap) throw new HangError(); };
const SHORT = Symbol('short-circuit');
const GLOBAL_NAMES = new Set(['Math', 'JSON', 'Object', 'Array', 'Number', 'String', 'Boolean', 'Date', 'Error', 'TypeError', 'RangeError', 'SyntaxError', 'ReferenceError', 'EvalError', 'URIError', 'RegExp', 'Map', 'Set', 'WeakMap', 'WeakSet',
  'parseInt', 'parseFloat', 'isNaN', 'isFinite', 'Infinity', 'NaN', 'undefined', 'BigInt', 'Symbol', 'Uint8Array', 'Uint16Array', 'Uint32Array', 'Int8Array', 'Int32Array', 'Float64Array', 'ArrayBuffer', 'DataView',
  'encodeURIComponent', 'decodeURIComponent', 'encodeURI', 'decodeURI', 'escape', 'unescape', 'Buffer', 'Reflect', 'Promise', 'Function', 'console', 'process', 'globalThis']);
const GLOBALS = new Proxy({}, { has: (_, k) => GLOBAL_NAMES.has(k), get: (_, k) => globalThis[k] });
const IMPLICIT = new Map();   // sloppy-mode assignment to an undeclared name

class Scope {
  constructor(parent, fnScope) { this.vars = new Map(); this.parent = parent; this.fn = fnScope || this; this.strict = parent ? parent.strict : false; }
  find(name) { for (let s = this; s; s = s.parent) if (s.vars.has(name)) return s; return null; }
}
const fnVarCache = new WeakMap();
function collectVars(stmts, out) { // names declared with `var` (hoisted to function scope), not entering nested functions
  const pat = (p) => { if (!p) return; switch (p[0]) { case 'pvar': out.add(p[1]); break; case 'pdef': pat(p[1]); break; case 'pobj': for (const [, q] of p[1]) pat(q); if (p[2]) out.add(p[2]); break; case 'parr': for (const q of p[1]) pat(q); if (p[2]) pat(p[2]); break; } };
  const st = (s) => {
    if (!s) return;
    switch (s[0]) {
      case 'var': pat(s[1]); break;
      case 'multi': s[1].forEach(st); break;
      case 'block': s[1].forEach(st); break;
      case 'if': st(s[2]); st(s[3]); break;
      case 'while': st(s[2]); break; case 'dowhile': st(s[1]); break;
      case 'for': st(s[1]); st(s[4]); break;
      case 'forof': case 'forin': if (s[1] === 'var') pat(s[2]); st(s[4]); break;
      case 'label': st(s[2]); break;
      case 'switch': for (const [, b] of s[2]) b.forEach(st); break;
      case 'try': s[1].forEach(st); if (s[3]) s[3].forEach(st); if (s[4]) s[4].forEach(st); break;
    }
  };
  stmts.forEach(st);
}
function hoistVars(stmts, fs) {
  let names = fnVarCache.get(stmts);
  if (!names) { const o = new Set(); collectVars(stmts, o); names = [...o]; fnVarCache.set(stmts, names); }
  for (const n of names) if (!fs.vars.has(n)) fs.vars.set(n, undefined);
}
function hoistFns(stmts, sc) { for (const s of stmts) if (s[0] === 'fndecl') sc.vars.set(s[1], makeFn(s[2], sc)); }

function lookup(sc, name) {
  const s = sc.find(name);
  if (s) return s.vars.get(name);
  if (IMPLICIT.has(name)) return IMPLICIT.get(name);
  if (name in GLOBALS) return GLOBALS[name];
  throw new ReferenceError(name + ' is not defined');
}
function assignVar(sc, name, v) {
  const s = sc.find(name);
  if (s) { s.vars.set(name, v); return; }
  if (!sc.strict) { IMPLICIT.set(name, v); return; }     // sloppy: creates a global
  throw new ReferenceError(name + ' is not defined');
}
function put(sc, o, k, v) {   // member write with the strict / sloppy meaning of the enclosing code
  if (sc.strict || o === null || o === undefined) { o[k] = v; return; }
  if (typeof o !== 'object' && typeof o !== 'function') return;
  Reflect.set(o, k, v);
}
const lenOfParams = (ps) => { let n = 0; for (const p of ps) { if (p.rest || p.def) break; n++; } return n; };
function makeFn(fn, scope) {
  const arrow = !!fn.arrow;
  const f = function (...args) {
    const s = new Scope(scope); s.fn = s; if (fn.strict) s.strict = true;
    if (!arrow) { s.vars.set('%this', s.strict || (this !== undefined && this !== null && (typeof this === 'object' || typeof this === 'function')) ? this : (this === undefined || this === null ? globalThis : Object(this))); s.vars.set('%args', args); }
    const ps = fn.params;
    for (let i = 0; i < ps.length; i++) {
      const p = ps[i];
      let v = p.rest ? args.slice(i) : args[i];
      if (v === undefined && p.def) v = ev(p.def, s);
      bindPat(p.pat, v, s, 'let');
    }
    if (fn.exprBody) return ev(fn.body, s);
    hoistVars(fn.body, s); hoistFns(fn.body, s);
    for (const st of fn.body) { const r = exec(st, s, EMPTY); if (r) { if (r.k === 'return') return r.v; } }
    return undefined;
  };
  Object.defineProperty(f, 'name', { value: fn.name || '', configurable: true });
  Object.defineProperty(f, 'length', { value: lenOfParams(fn.params), configurable: true });
  return f;
}
const EMPTY = [];
function thisOf(sc) { for (let s = sc; s; s = s.parent) if (s.vars.has('%this')) return s.vars.get('%this'); return undefined; }
function argsOf(sc) { for (let s = sc; s; s = s.parent) if (s.vars.has('%args')) return s.vars.get('%args'); return []; }

function bindPat(p, v, sc, kind) { // kind: 'let' | 'const' (declare here) | 'var' (declare in function scope: already hoisted, assign) | 'assign'
  switch (p[0]) {
    case 'pvar': {
      const n = p[1];
      if (kind === 'let' || kind === 'const') sc.vars.set(n, v);
      else if (kind === 'var') { const s = sc.find(n); (s || sc.fn).vars.set(n, v); }
      else assignVar(sc, n, v);
      return;
    }
    case 'var': assignVar(sc, p[1], v); return;
    case 'get': { const o = ev(p[1], sc); const k = ev(p[2], sc); put(sc, o, k, v); return; }
    case 'pdef': { if (v === undefined) v = ev(p[2], sc); bindPat(p[1], v, sc, kind); return; }
    case 'pobj': {
      if (v === null || v === undefined) throw new TypeError('Cannot destructure ' + v);
      const used = [];
      for (const [kE, q] of p[1]) { const k = ev(kE, sc); used.push(typeof k === 'symbol' ? k : String(k)); bindPat(q, v[k], sc, kind); }
      if (p[2]) { const rest = {}; for (const k of Reflect.ownKeys(Object(v))) if (!used.includes(k) && Object.prototype.propertyIsEnumerable.call(Object(v), k)) rest[k] = v[k]; bindPat(['pvar', p[2]], rest, sc, kind); }
      return;
    }
    case 'parr': {
      if (v === null || v === undefined) throw new TypeError(v + ' is not iterable');
      const arr = [...v];
      p[1].forEach((q, i) => { if (q) bindPat(q, arr[i], sc, kind); });
      if (p[2]) bindPat(p[2], arr.slice(p[1].length), sc, kind);
      return;
    }
  }
  throw new Error('LW1: bad pattern ' + p[0]);
}

const BIN = {
  add: (a, b) => a + b, sub: (a, b) => a - b, mul: (a, b) => a * b, div: (a, b) => a / b, mod: (a, b) => a % b, pow: (a, b) => a ** b,
  band: (a, b) => a & b, bor: (a, b) => a | b, bxor: (a, b) => a ^ b, shl: (a, b) => a << b, shr: (a, b) => a >> b, ushr: (a, b) => a >>> b,
  lt: (a, b) => a < b, le: (a, b) => a <= b, gt: (a, b) => a > b, ge: (a, b) => a >= b,
  seq: (a, b) => a === b, sne: (a, b) => a !== b, leq: (a, b) => a == b, lne: (a, b) => a != b,
  in: (a, b) => a in b, instanceof: (a, b) => a instanceof b,
};
const ASSIGNOP = { '+=': 'add', '-=': 'sub', '*=': 'mul', '/=': 'div', '%=': 'mod', '**=': 'pow', '&=': 'band', '|=': 'bor', '^=': 'bxor', '<<=': 'shl', '>>=': 'shr', '>>>=': 'ushr' };
const numLit = (x) => x === 'NaN' ? NaN : x === 'Infinity' ? Infinity : x === '-Infinity' ? -Infinity : x === '-0' ? -0 : x;
function evArgs(args, sc) {
  const out = [];
  for (const a of args) { if (a[0] === 'spread') out.push(...ev(a[1], sc)); else out.push(ev(a, sc)); }
  return out;
}
function kindOf(v) { return v === null ? 'null' : Array.isArray(v) ? 'array' : v instanceof RegExp ? 'regexp' : v instanceof Map ? 'map' : v instanceof Set ? 'set' : v instanceof Date ? 'date' : typeof v; }
export function ev(e, sc) {
  tick();
  switch (e[0]) {
    case 'num': return numLit(e[1]);
    case 'str': return e[1];
    case 'bool': return e[1];
    case 'null': return null;
    case 'undef': return undefined;
    case 'bigint': return BigInt(e[1]);
    case 'regex': return new RegExp(e[1], e[2]);
    case 'var': return lookup(sc, e[1]);
    case 'this': return thisOf(sc);
    case 'args': return argsOf(sc);
    case 'tpl': { let r = e[1][0]; for (let i = 0; i < e[2].length; i++) r += String(ev(e[2][i], sc)) + e[1][i + 1]; return r; }
    case 'arr': { const r = []; for (const it of e[1]) { if (it[0] === 'spread') r.push(...ev(it[1], sc)); else if (it[0] === 'hole') r.length++; else r.push(ev(it, sc)); } return r; }
    case 'obj': {
      const o = {};
      for (const p of e[1]) {
        if (p[0] === 'kv') { const k = ev(p[1], sc); const v = ev(p[2], sc); if (k === '__proto__' && p[3] !== 'computed') Object.setPrototypeOf(o, v); else Object.defineProperty(o, k, { value: v, writable: true, enumerable: true, configurable: true }); }
        else if (p[0] === 'spread') Object.assign(o, ev(p[1], sc));
        else if (p[0] === 'getter') Object.defineProperty(o, ev(p[1], sc), { get: makeFn(p[2], sc), enumerable: true, configurable: true });
        else if (p[0] === 'setter') Object.defineProperty(o, ev(p[1], sc), { set: makeFn(p[2], sc), enumerable: true, configurable: true });
      }
      return o;
    }
    case 'fn': { if (e[1].selfBind) { const s2 = new Scope(sc, sc.fn); const f = makeFn(e[1], s2); s2.vars.set(e[1].name, f); return f; } return makeFn(e[1], sc); }
    case 'un': {
      const op = e[1];
      if (op === 'typeof' && e[2][0] === 'var' && !sc.find(e[2][1]) && !(e[2][1] in GLOBALS)) return 'undefined';
      const a = ev(e[2], sc);
      switch (op) { case 'neg': return -a; case 'pos': return +a; case 'not': return !a; case 'bitnot': return ~a; case 'typeof': return typeof a; case 'void': return undefined; }
      throw new Error('LW1 un ' + op);
    }
    case 'bin': { const a = ev(e[2], sc); const b = ev(e[3], sc); return BIN[e[1]](a, b); }
    case 'and': { const a = ev(e[1], sc); return a ? ev(e[2], sc) : a; }
    case 'or': { const a = ev(e[1], sc); return a ? a : ev(e[2], sc); }
    case 'nullish': { const a = ev(e[1], sc); return a !== null && a !== undefined ? a : ev(e[2], sc); }
    case 'cond': return ev(e[1], sc) ? ev(e[2], sc) : ev(e[3], sc);
    case 'opt-chain': { try { return ev(e[1], sc); } catch (x) { if (x === SHORT) return undefined; throw x; } }
    case 'get': { const o = ev(e[1], sc); if (e[3] && (o === null || o === undefined)) throw SHORT; const k = ev(e[2], sc); return o[k]; }
    case 'call': {
      const f = ev(e[1], sc); if (e[3] && (f === null || f === undefined)) throw SHORT;
      const a = evArgs(e[2], sc);
      if (typeof f !== 'function') throw new TypeError((e[4] || 'expression') + ' is not a function');
      return f(...a);
    }
    case 'mcall': {
      const o = ev(e[1], sc); if (e[4] && (o === null || o === undefined)) throw SHORT;
      if (o === null || o === undefined) throw new TypeError("Cannot read properties of " + o + " (reading '" + e[2] + "')");
      const nm = typeof e[2] === 'string' ? e[2] : ev(e[2], sc); const f = o[nm]; const a = evArgs(e[3], sc);
      if (typeof f !== 'function') { if (e[4] && (f === null || f === undefined)) throw SHORT; throw new TypeError((e[5] || String(nm)) + ' is not a function'); }
      if (ctx.trace) ctx.used.add(kindOf(o) + '.' + String(nm));
      return f.apply(o, a);
    }
    case 'new': { const f = ev(e[1], sc); const a = evArgs(e[2], sc); if (typeof f !== 'function') throw new TypeError((e[3] || 'expression') + ' is not a constructor'); if (ctx.trace) ctx.used.add('new.' + (f.name || '?')); return new f(...a); }
    case 'assign': {
      const op = e[1], t = e[2];
      if (op === '=') {
        if (t[0] === 'var') { const v = ev(e[3], sc); assignVar(sc, t[1], v); return v; }
        if (t[0] === 'get') { const o = ev(t[1], sc); const k = ev(t[2], sc); const v = ev(e[3], sc); put(sc, o, k, v); return v; }
        const v = ev(e[3], sc); bindPat(t, v, sc, 'assign'); return v;
      }
      // compound / logical
      if (t[0] === 'var') {
        const cur = lookup(sc, t[1]);
        if (op === '&&=') { if (!cur) return cur; const v = ev(e[3], sc); assignVar(sc, t[1], v); return v; }
        if (op === '||=') { if (cur) return cur; const v = ev(e[3], sc); assignVar(sc, t[1], v); return v; }
        if (op === '??=') { if (cur !== null && cur !== undefined) return cur; const v = ev(e[3], sc); assignVar(sc, t[1], v); return v; }
        const v = BIN[ASSIGNOP[op]](cur, ev(e[3], sc)); assignVar(sc, t[1], v); return v;
      }
      if (t[0] === 'get') {
        const o = ev(t[1], sc); const k = ev(t[2], sc); const cur = o[k];
        if (op === '&&=') { if (!cur) return cur; const v = ev(e[3], sc); put(sc, o, k, v); return v; }
        if (op === '||=') { if (cur) return cur; const v = ev(e[3], sc); put(sc, o, k, v); return v; }
        if (op === '??=') { if (cur !== null && cur !== undefined) return cur; const v = ev(e[3], sc); put(sc, o, k, v); return v; }
        const v = BIN[ASSIGNOP[op]](cur, ev(e[3], sc)); put(sc, o, k, v); return v;
      }
      throw new Error('LW1 bad compound target');
    }
    case 'update': {
      const d = e[1] === '++' ? 1 : -1, pre = e[2], t = e[3];
      if (t[0] === 'var') { const old = lookup(sc, t[1]); const n = typeof old === 'bigint' ? old + BigInt(d) : Number(old) + d; assignVar(sc, t[1], n); return pre ? n : (typeof old === 'bigint' ? old : Number(old)); }
      const o = ev(t[1], sc); const k = ev(t[2], sc); const old = o[k]; const n = typeof old === 'bigint' ? old + BigInt(d) : Number(old) + d; put(sc, o, k, n); return pre ? n : (typeof old === 'bigint' ? old : Number(old));
    }
    case 'delete': { const t = e[1]; if (t[0] !== 'get') return true; const o = ev(t[1], sc); const k = ev(t[2], sc); if (o === null || o === undefined) throw new TypeError('Cannot convert undefined or null to object'); return sc.strict ? delete o[k] : Reflect.deleteProperty(Object(o), k); }
    case 'seq': { let r; for (const x of e[1]) r = ev(x, sc); return r; }
    case 'spread': throw new Error('LW1 spread outside list');
  }
  throw new Error('LW1 unknown expression ' + e[0]);
}

// completion: undefined | {k:'break'|'continue', label} | {k:'return', v}
function ctlOf(r, labels) { // for loops: 0 continue looping, 1 stop loop normally, else propagate r
  if (!r) return 0;
  if (r.k === 'break') return (r.label == null || labels.includes(r.label)) ? 1 : r;
  if (r.k === 'continue') return (r.label == null || labels.includes(r.label)) ? 0 : r;
  return r;
}
function declare(kind, pat, v, sc) { bindPat(pat, v, sc, kind); }
function execBlock(stmts, sc, labels) {
  const bs = new Scope(sc, sc.fn); hoistFns(stmts, bs);
  for (const s of stmts) { const r = exec(s, bs, EMPTY); if (r) return r; }
  return undefined;
}
function declNames(p, out) { if (!p) return; switch (p[0]) { case 'pvar': out.push(p[1]); break; case 'pdef': declNames(p[1], out); break; case 'pobj': for (const [, q] of p[1]) declNames(q, out); if (p[2]) out.push(p[2]); break; case 'parr': for (const q of p[1]) declNames(q, out); if (p[2]) declNames(p[2], out); break; } }
export function exec(s, sc, labels) {
  tick();
  switch (s[0]) {
    case 'empty': case 'directive': return undefined;
    case 'expr': ev(s[1], sc); return undefined;
    case 'let': case 'const': { if (s[2] === null) { bindPat(s[1], undefined, sc, 'let'); return undefined; } declare(s[0], s[1], ev(s[2], sc), sc); return undefined; }
    case 'var': { if (s[2] === null) return undefined; declare('var', s[1], ev(s[2], sc), sc); return undefined; }
    case 'fndecl': return undefined;   // hoisted
    case 'multi': for (const d of s[1]) exec(d, sc, EMPTY); return undefined;
    case 'return': return { k: 'return', v: s[1] ? ev(s[1], sc) : undefined };
    case 'throw': throw ev(s[1], sc);
    case 'if': if (ev(s[1], sc)) return exec(s[2], sc, EMPTY); else if (s[3]) return exec(s[3], sc, EMPTY); return undefined;
    case 'block': return execBlock(s[1], sc, labels);
    case 'break': return { k: 'break', label: s[1] };
    case 'continue': return { k: 'continue', label: s[1] };
    case 'label': { const r = exec(s[2], sc, [...labels, s[1]]); if (r && r.k === 'break' && r.label === s[1]) return undefined; return r; }
    case 'while': { while (ev(s[1], sc)) { const c = ctlOf(exec(s[2], sc, EMPTY), labels); if (c === 1) break; if (c) return c; } return undefined; }
    case 'dowhile': { do { const c = ctlOf(exec(s[1], sc, EMPTY), labels); if (c === 1) break; if (c) return c; } while (ev(s[2], sc)); return undefined; }
    case 'for': {
      const init = s[1], names = [];
      let cur = new Scope(sc, sc.fn);
      const first = init && (init[0] === 'multi' ? init[1][0] : init);
      const perIter = first && (first[0] === 'let' || first[0] === 'const');
      if (perIter) for (const d of (init[0] === 'multi' ? init[1] : [init])) declNames(d[1], names);
      if (init) exec(init, cur, EMPTY);
      const copy = () => { const n = new Scope(sc, sc.fn); for (const nm of names) n.vars.set(nm, cur.vars.get(nm)); return n; };
      if (perIter) cur = copy();
      for (; ;) {
        if (s[2] && !ev(s[2], cur)) break;
        const c = ctlOf(exec(s[4], cur, EMPTY), labels); if (c === 1) break; if (c) return c;
        if (perIter) cur = copy();
        if (s[3]) ev(s[3], cur);
      }
      return undefined;
    }
    case 'forof': case 'forin': {
      const coll = ev(s[3], sc);
      if (s[0] === 'forof') {
        for (const x of coll) { const is = new Scope(sc, sc.fn); bindPat(s[2], x, is, s[1] === 'var' ? 'var' : s[1] === 'assign' ? 'assign' : 'let'); const c = ctlOf(exec(s[4], is, EMPTY), labels); if (c === 1) break; if (c) return c; }
      } else {
        for (const x in coll) { const is = new Scope(sc, sc.fn); bindPat(s[2], x, is, s[1] === 'var' ? 'var' : s[1] === 'assign' ? 'assign' : 'let'); const c = ctlOf(exec(s[4], is, EMPTY), labels); if (c === 1) break; if (c) return c; }
      }
      return undefined;
    }
    case 'switch': {
      const d = ev(s[1], sc); const bs = new Scope(sc, sc.fn); const cases = s[2];
      for (const [, body] of cases) hoistFns(body, bs);
      let start = -1;
      for (let i = 0; i < cases.length; i++) { if (cases[i][0] !== null && ev(cases[i][0], bs) === d) { start = i; break; } }
      if (start < 0) start = cases.findIndex(c => c[0] === null);
      if (start < 0) return undefined;
      for (let i = start; i < cases.length; i++) for (const st of cases[i][1]) {
        const r = exec(st, bs, EMPTY);
        if (r) { if (r.k === 'break' && r.label == null) return undefined; return r; }
      }
      return undefined;
    }
    case 'try': {
      const [, body, cpat, cbody, fbody] = s;
      let res, thrown = false, err;
      try { res = execBlock(body, sc, EMPTY); }
      catch (x) {
        if (x === SHORT || x instanceof HangError) throw x;
        if (cbody) {
          try { const cs = new Scope(sc, sc.fn); if (cpat) bindPat(cpat, x, cs, 'let'); res = execBlock(cbody, cs, EMPTY); }
          catch (y) { if (y instanceof HangError) throw y; thrown = true; err = y; }
        } else { thrown = true; err = x; }
      }
      if (fbody) { const fr = execBlock(fbody, sc, EMPTY); if (fr) return fr; }
      if (thrown) throw err;
      return res;
    }
  }
  throw new Error('LW1 unknown statement ' + s[0]);
}

// ---- modules
// prog: array of statements. loader: {resolve(spec, fromId) -> {id, prog} | null}. CommonJS shape (module/exports/require) and ES shape (import/export) both work.
const registry = new Map();
export function newRegistry() { return new Map(); }
export function runModule(id, prog, host, reg = registry) {
  ctx.steps = 0;
  const mod = { id, exports: {}, scope: null, esm: {} };
  reg.set(id, mod);
  const sc = new Scope(null); sc.fn = sc;
  const cjs = { exports: mod.exports };
  sc.vars.set('module', cjs); sc.vars.set('exports', cjs.exports); sc.vars.set('%this', cjs.exports);
  sc.vars.set('require', (spec) => host.require(spec, id, reg));
  mod.scope = sc; mod.cjs = cjs;
  sc.strict = prog.some(st => st[0] === 'directive' || st[0] === 'import' || st[0] === 'export' || st[0] === 'export-default');
  hoistVars(prog, sc);
  // ES imports hoisted: resolve first
  for (const st of prog) if (st[0] === 'import') {
    const m = host.importModule(st[1], id, reg);
    for (const [imp, loc] of st[2]) sc.vars.set(loc, imp === '*' ? m.esm : m.esm[imp] !== undefined || imp in m.esm ? m.esm[imp] : m.cjs.exports[imp]);
  }
  hoistFns(prog, sc);
  for (const st of prog) {
    if (st[0] === 'import') continue;
    if (st[0] === 'export') { continue; }
    if (st[0] === 'export-default') { mod.esm.default = ev(st[1], sc); continue; }
    const r = exec(st, sc, EMPTY); if (r && r.k === 'return') break;
  }
  for (const st of prog) if (st[0] === 'export') for (const [loc, exp] of st[1]) Object.defineProperty(mod.esm, exp, { get: () => lookup(sc, loc), enumerable: true });
  return mod;
}
export function getTop(mod, name) {
  const dot = name.split('.');
  if (name === 'module.exports' || name === 'default') return mod.cjs.exports !== undefined && typeof mod.cjs.exports === 'function' ? mod.cjs.exports : (mod.esm.default !== undefined ? mod.esm.default : mod.cjs.exports);
  const s = mod.scope; if (s.vars.has(name)) return s.vars.get(name);
  if (name in mod.esm) return mod.esm[name];
  if (dot.length === 2 && dot[0] === 'exports') return mod.cjs.exports[dot[1]];
  return undefined;
}
