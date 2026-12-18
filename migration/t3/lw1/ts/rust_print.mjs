// LW1 -> Rust printer for the TYPED subset (numbers f64, booleans, strings as UTF-16 Vec<u16>), exact JS meaning.
// Everything outside the subset is "not printable" with a reason (never guessed). Libm functions (sin cos pow exp log ...) are NOT printable:
// V8 uses its own fdlibm port and Rust calls the platform libm: last-bit differences are possible (see model/r7/PRIMITIVES.md, UNSAFE pow).
export class Unprint extends Error { }
const NO = (m) => { throw new Unprint(m); };

class TV { constructor() { this.p = null; this.k = null; } }       // type variable
const find = (t) => { if (typeof t === 'string') return t; while (t.p) t = t.p; return t.k || t; };
function unify(a, b) {
  a = find(a); b = find(b);
  if (a === b) return;
  if (typeof a === 'string' && typeof b === 'string') NO('type clash ' + a + ' vs ' + b);
  if (typeof a === 'string') { b.k = a; return; }
  if (typeof b === 'string') { a.k = b; return; }
  a.p = b;
}
const res = (t) => { const r = find(t); if (typeof r !== 'string') NO('type not determined'); return r; };
const rty = (t) => ({ num: 'f64', bool: 'bool', str: 'S', void: '()' })[res(t)];
const MATH_OK = { floor: 'f64::floor', ceil: 'f64::ceil', abs: 'f64::abs', sqrt: 'f64::sqrt', trunc: 'f64::trunc' };
const LIBM = new Set(['sin', 'cos', 'tan', 'asin', 'acos', 'atan', 'atan2', 'exp', 'log', 'log2', 'log10', 'pow', 'cbrt', 'hypot', 'sinh', 'cosh', 'tanh', 'expm1', 'log1p', 'fround']);
const MATH_CONST = { PI: 'std::f64::consts::PI', E: 'std::f64::consts::E', LN2: 'std::f64::consts::LN_2', LN10: 'std::f64::consts::LN_10', SQRT2: 'std::f64::consts::SQRT_2' };

export const RUNTIME = `
#![allow(unused, unused_mut, unused_variables, unreachable_code, unused_labels, non_snake_case, dead_code, unused_parens)]
type S = Vec<u16>;
fn to_i32(x: f64) -> i32 { if !x.is_finite() { 0 } else { let m = x.trunc().rem_euclid(4294967296.0); (m as u32) as i32 } }
fn to_u32(x: f64) -> u32 { if !x.is_finite() { 0 } else { let m = x.trunc().rem_euclid(4294967296.0); m as u32 } }
fn js_band(a: f64, b: f64) -> f64 { (to_i32(a) & to_i32(b)) as f64 }
fn js_bor(a: f64, b: f64) -> f64 { (to_i32(a) | to_i32(b)) as f64 }
fn js_bxor(a: f64, b: f64) -> f64 { (to_i32(a) ^ to_i32(b)) as f64 }
fn js_shl(a: f64, b: f64) -> f64 { to_i32(a).wrapping_shl(to_u32(b) & 31) as f64 }
fn js_shr(a: f64, b: f64) -> f64 { (to_i32(a) >> (to_u32(b) & 31)) as f64 }
fn js_ushr(a: f64, b: f64) -> f64 { (to_u32(a) >> (to_u32(b) & 31)) as f64 }
fn js_bnot(a: f64) -> f64 { (!to_i32(a)) as f64 }
fn js_imul(a: f64, b: f64) -> f64 { to_i32(a).wrapping_mul(to_i32(b)) as f64 }
fn truthy_num(x: f64) -> bool { !(x == 0.0 || x.is_nan()) }
fn js_min(a: f64, b: f64) -> f64 { if a.is_nan() || b.is_nan() { f64::NAN } else if a == 0.0 && b == 0.0 { if a.is_sign_negative() { a } else { b } } else if a < b { a } else { b } }
fn js_max(a: f64, b: f64) -> f64 { if a.is_nan() || b.is_nan() { f64::NAN } else if a == 0.0 && b == 0.0 { if a.is_sign_negative() { b } else { a } } else if a > b { a } else { b } }
fn js_round(x: f64) -> f64 { if !x.is_finite() || x == 0.0 { return x; } if x.abs() >= 4503599627370496.0 { return x; } let f = x.floor(); let r = if x - f >= 0.5 { f + 1.0 } else { f }; if r == 0.0 && x < 0.0 { -0.0 } else { r } }
fn js_sign(x: f64) -> f64 { if x.is_nan() || x == 0.0 { x } else if x > 0.0 { 1.0 } else { -1.0 } }
fn js_is_int(x: f64) -> bool { x.is_finite() && x.trunc() == x }
fn to_int_or_inf(x: f64) -> f64 { if x.is_nan() { 0.0 } else if x.is_infinite() { x } else { x.trunc() + 0.0 } }
fn rel_idx(x: f64, len: usize) -> usize { let i = to_int_or_inf(x); let l = len as f64; if i < 0.0 { let v = l + i; if v < 0.0 { 0 } else { v as usize } } else if i > l { len } else { i as usize } }
fn clamp_idx(x: f64, len: usize) -> usize { let i = to_int_or_inf(x); let l = len as f64; if i < 0.0 { 0 } else if i > l { len } else { i as usize } }
fn s_len(s: &S) -> f64 { s.len() as f64 }
fn s_code_at(s: &S, i: f64) -> f64 { let i = to_int_or_inf(i); if i < 0.0 || i >= s.len() as f64 { f64::NAN } else { s[i as usize] as f64 } }
fn s_char_at(s: &S, i: f64) -> S { let i = to_int_or_inf(i); if i < 0.0 || i >= s.len() as f64 { vec![] } else { vec![s[i as usize]] } }
fn s_slice(s: &S, a: f64, b: Option<f64>) -> S { let n = s.len(); let from = rel_idx(a, n); let to = match b { Some(b) => rel_idx(b, n), None => n }; if from >= to { vec![] } else { s[from..to].to_vec() } }
fn s_substring(s: &S, a: f64, b: Option<f64>) -> S { let n = s.len(); let x = clamp_idx(a, n); let y = match b { Some(b) => clamp_idx(b, n), None => n }; let (lo, hi) = if x > y { (y, x) } else { (x, y) }; s[lo..hi].to_vec() }
fn s_index_of(s: &S, t: &S) -> f64 { if t.len() > s.len() { return -1.0; } for i in 0..=(s.len() - t.len()) { if s[i..i + t.len()] == t[..] { return i as f64; } } -1.0 }
fn s_cat(a: S, b: S) -> S { let mut r = a; r.extend(b); r }
fn s_lt(a: &S, b: &S) -> bool { a < b }
fn s_from_code(x: f64) -> S { vec![(to_u32(x) & 0xFFFF) as u16] }
fn s_lit(x: &str) -> S { x.encode_utf16().collect() }
`;

export function makePrinter(defs, consts) {
  // defs: name -> Fn term ; consts: name -> E term (module-level constants)
  const fnInfo = new Map();     // name -> {params:[TV], ret:TV, emit: thunk}
  const constInfo = new Map();
  const order = [];
  function ensureFn(name) {
    if (fnInfo.has(name)) return fnInfo.get(name);
    const f = defs[name]; if (!f) NO('call of unknown function ' + name);
    if (f.arrow && f.exprBody === false) { /* arrow with block body: fine */ }
    const info = { name, params: f.params.map(() => new TV()), ret: new TV(), body: null };
    fnInfo.set(name, info); order.push(name);
    walkFn(f, info);
    return info;
  }
  function ensureConst(name) {
    if (constInfo.has(name)) return constInfo.get(name);
    const e = consts[name]; if (!e) NO('module value ' + name + ' not a printable constant');
    const info = { name, ty: new TV(), code: null }; constInfo.set(name, info);
    const env = { vars: new Map(), loops: [], fnName: null };
    const r = walkE(e, env); unify(info.ty, r.t); info.code = r.c;
    return info;
  }
  function walkFn(f, info) {
    if (f.params.some(p => p.def || p.rest || p.pat[0] !== 'pvar')) NO('params: default/rest/destructuring');
    const env = { vars: new Map(), loops: [], fnName: info.name, ret: info.ret, scopes: [{ declared: new Set(f.params.map(p => p.pat[1])), prev: new Map() }] };
    f.params.forEach((p, i) => env.vars.set(p.pat[1], info.params[i]));
    if (f.exprBody) { const r = walkE(f.body, env); unify(info.ret, r.t); info.body = () => `return Ok(${r.c()});`; info.env = env; return; }
    const body = walkBlock(f.body, env);
    if (!alwaysEnds(f.body)) NO('function can fall off the end (undefined result)');
    info.body = body; info.env = env;
  }
  function alwaysEnds(ss) { const l = ss[ss.length - 1]; if (!l) return false; if (l[0] === 'return' || l[0] === 'throw') return true; if (l[0] === 'if') return !!l[3] && alwaysEnds([l[2]]) && alwaysEnds([l[3]]); if (l[0] === 'block') return alwaysEnds(l[1]); if (l[0] === 'while' && l[1][0] === 'bool' && l[1][1] === true) return true; return false; }
  const id = (n) => 'v_' + n.replace(/[^\w]/g, '_');
  // ---- statements -> thunk returning lines
  function pushScope(env) { env.scopes.push({ declared: new Set(), prev: new Map() }); }
  function popScope(env) { const sc = env.scopes.pop(); for (const [n, p] of sc.prev) { if (p === undefined) env.vars.delete(n); else env.vars.set(n, p); } }
  // `var x;` immediately followed by `x = e;` is the same as `var x = e;` (the undefined value is never observed)
  function mergeDecls(ss) { const out = []; for (let i = 0; i < ss.length; i++) { const d = ss[i], nx = ss[i + 1]; if ((d[0] === 'var' || d[0] === 'let') && d[1][0] === 'pvar' && d[2] === null && nx && nx[0] === 'expr' && nx[1][0] === 'assign' && nx[1][1] === '=' && nx[1][2][0] === 'var' && nx[1][2][1] === d[1][1]) { out.push([d[0], d[1], nx[1][3]]); i++; } else out.push(d); } return out; }
  function walkBlock(ss, env) { const ts = mergeDecls(ss).map(s => walkS(s, env)); return () => ts.flatMap(t => t()); }
  let lbl = 0;
  function walkS(s, env) {
    switch (s[0]) {
      case 'empty': case 'directive': return () => [];
      case 'fndecl': NO('nested function (closure)');
      case 'let': case 'const': case 'var': {
        if (s[1][0] !== 'pvar') NO('destructuring declaration');
        const n = s[1][1]; if (s[2] === null) NO('declaration without initial value (undefined)');
        const r = walkE(s[2], env);
        const sc = env.scopes[env.scopes.length - 1];
        if (sc.declared.has(n)) { const tv0 = env.vars.get(n); unify(tv0, r.t); return () => [`${id(n)} = ${r.c()};`]; }   // redeclaration in the same scope = assignment
        sc.prev.set(n, env.vars.get(n)); sc.declared.add(n);
        const tv = new TV(); env.vars.set(n, tv); unify(tv, r.t);
        return () => [`let mut ${id(n)}: ${rty(tv)} = ${r.c()};`];
      }
      case 'expr': { const r = walkEffect(s[1], env); return () => r(); }
      case 'return': { if (!s[1]) NO('return without value'); const r = walkE(s[1], env); unify(env.ret, r.t); return () => [`return Ok(${r.c()});`]; }
      case 'throw': {
        const e = s[1]; let cls = 'Error';
        if (e[0] === 'new' && e[1][0] === 'var') cls = e[1][1]; else NO('throw of a non-error value');
        let msg = ''; if (e[2][0] && e[2][0][0] === 'str') msg = e[2][0][1];
        else if (e[2].length) { /* dynamic message: class only */ }
        return () => [`return Err(${JSON.stringify(cls)}.to_string());`];
      }
      case 'if': { const c = cond(walkE(s[1], env)); const a = walkS(s[2], env); const b = s[3] ? walkS(s[3], env) : null; return () => [`if ${c()} {`, ...a(), b ? '} else {' : '', ...(b ? b() : []), '}'].filter(x => x !== ''); }
      case 'block': { pushScope(env); const b = walkBlock(s[1], env); popScope(env); return () => ['{', ...b(), '}']; }
      case 'while': case 'dowhile': {
        const id0 = lbl++; const lp = { brk: `'l${id0}`, cont: `'c${id0}`, labels: env.pendingLabels || [] }; env.pendingLabels = null;
        env.loops.push(lp);
        const c = s[0] === 'while' ? cond(walkE(s[1], env)) : cond(walkE(s[2], env)); const b = walkS(s[0] === 'while' ? s[2] : s[1], env);
        env.loops.pop();
        if (s[0] === 'while') return () => [`${lp.brk}: loop {`, `if !(${c()}) { break; }`, `${lp.cont}: {`, ...b(), '}', '}'];
        return () => [`${lp.brk}: loop {`, `${lp.cont}: {`, ...b(), '}', `if !(${c()}) { break; }`, '}'];
      }
      case 'for': {
        const id0 = lbl++; const lp = { brk: `'l${id0}`, cont: `'c${id0}`, labels: env.pendingLabels || [] }; env.pendingLabels = null;
        pushScope(env);
        const init = s[1] ? (s[1][0] === 'multi' ? s[1][1].map(x => walkS(x, env)) : [walkS(s[1], env)]) : [];
        env.loops.push(lp);
        const c = s[2] ? cond(walkE(s[2], env)) : null; const u = s[3] ? walkEffect(s[3], env) : null; const b = walkS(s[4], env);
        env.loops.pop(); popScope(env);
        return () => ['{', ...init.flatMap(t => t()), `${lp.brk}: loop {`, c ? `if !(${c()}) { break; }` : '', `${lp.cont}: {`, ...b(), '}', ...(u ? u() : []), '}', '}'].filter(x => x !== '');
      }
      case 'label': { env.pendingLabels = [...(env.pendingLabels || []), s[1]]; const inner = walkS(s[2], env); env.pendingLabels = null; return inner; }
      case 'break': case 'continue': {
        let lp; if (s[1] === null) lp = env.loops[env.loops.length - 1]; else lp = [...env.loops].reverse().find(l => l.labels.includes(s[1]));
        if (!lp) NO('break/continue target');
        return () => [s[0] === 'break' ? `break ${lp.brk};` : `break ${lp.cont};`];
      }
    }
    NO('statement ' + s[0]);
  }
  function cond(r) { return () => { const t = res(r.t); const c = r.c(); return t === 'bool' ? c : t === 'num' ? `truthy_num(${c})` : t === 'str' ? `!(${c}).is_empty()` : NO('truthiness'); }; }
  // expression used as a statement (assignment, update, call)
  function walkEffect(e, env) {
    if (e[0] === 'assign' || e[0] === 'update') { const r = walkE(e, env, true); return () => [r.c() + ';']; }
    if (e[0] === 'seq') { const ts = e[1].map(x => walkEffect(x, env)); return () => ts.flatMap(t => t()); }
    NO('expression statement ' + e[0]);
  }
  // ---- expressions: {t: type, c: thunk -> Rust code}
  const num = (c) => ({ t: 'num', c: () => c });
  function walkE(e, env, stmt = false) {
    switch (e[0]) {
      case 'num': { const x = e[1]; const v = x === 'NaN' ? NaN : x === 'Infinity' ? Infinity : x === '-Infinity' ? -Infinity : x === '-0' ? -0 : x; const bits = (() => { const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, v); return b.getBigUint64(0).toString(16); })(); return num(`f64::from_bits(0x${bits}u64)`); }
      case 'bool': return { t: 'bool', c: () => String(e[1]) };
      case 'str': { const u = []; for (let i = 0; i < e[1].length; i++) u.push(e[1].charCodeAt(i)); return { t: 'str', c: () => `(vec![${u.map(x => x + "u16").join(",")}] as Vec<u16>)` }; }
      case 'var': {
        const n = e[1]; if (env.vars.has(n)) { const tv = env.vars.get(n); return { t: tv, c: () => res(tv) === 'str' ? `${id(n)}.clone()` : id(n) }; }
        if (fnInfo.has(n) || n in defsRef) NO('function used as a value');
        const ci = ensureConst(n); return { t: ci.ty, c: () => `c_${n.replace(/[^\w]/g, '_')}()` };
      }
      case 'un': {
        const a = walkE(e[2], env);
        if (e[1] === 'neg') { unify(a.t, 'num'); return { t: 'num', c: () => `(-(${a.c()}))` }; }
        if (e[1] === 'pos') { unify(a.t, 'num'); return a; }
        if (e[1] === 'not') { const c = cond(a); return { t: 'bool', c: () => `(!(${c()}))` }; }
        if (e[1] === 'bitnot') { unify(a.t, 'num'); return { t: 'num', c: () => `js_bnot(${a.c()})` }; }
        if (e[1] === 'typeof') NO('typeof'); NO('unary ' + e[1]);
      }
      case 'bin': {
        const a = walkE(e[2], env), b = walkE(e[3], env), op = e[1];
        const NUMOPS = { sub: '-', mul: '*', div: '/', mod: '%' }; const BIT = { band: 'js_band', bor: 'js_bor', bxor: 'js_bxor', shl: 'js_shl', shr: 'js_shr', ushr: 'js_ushr' };
        if (NUMOPS[op]) { unify(a.t, 'num'); unify(b.t, 'num'); return { t: 'num', c: () => `(${a.c()} ${NUMOPS[op]} ${b.c()})` }; }
        if (BIT[op]) { unify(a.t, 'num'); unify(b.t, 'num'); return { t: 'num', c: () => `${BIT[op]}(${a.c()}, ${b.c()})` }; }
        if (op === 'add') { unify(a.t, b.t); const t = a.t; return { t, c: () => res(t) === 'str' ? `s_cat(${a.c()}, ${b.c()})` : res(t) === 'num' ? `(${a.c()} + ${b.c()})` : NO('+ on booleans') }; }
        if (['lt', 'le', 'gt', 'ge'].includes(op)) { unify(a.t, b.t); const rel = { lt: '<', le: '<=', gt: '>', ge: '>=' }[op]; return { t: 'bool', c: () => { const t = res(a.t); if (t === 'num') return `(${a.c()} ${rel} ${b.c()})`; if (t === 'str') return `(${a.c()} ${rel} ${b.c()})`; return NO('compare of ' + t); } }; }
        if (op === 'seq' || op === 'sne') { unify(a.t, b.t); return { t: 'bool', c: () => `(${a.c()} ${op === 'seq' ? '==' : '!='} ${b.c()})` }; }
        if (op === 'leq' || op === 'lne') { unify(a.t, b.t); return { t: 'bool', c: () => `(${a.c()} ${op === 'leq' ? '==' : '!='} ${b.c()})` }; }   // same static type: == equals ===
        NO('binary ' + op + (op === 'pow' ? ' (V8 pow differs from libm in the last bit)' : ''));
      }
      case 'and': case 'or': {
        const a = walkE(e[1], env), b = walkE(e[2], env); unify(a.t, b.t); const t = a.t;
        return { t, c: () => { const T = res(t); if (T === 'bool') return `(${a.c()} ${e[0] === 'and' ? '&&' : '||'} ${b.c()})`; const ca = cond({ t, c: a.c })(); return e[0] === 'and' ? `(if ${ca} { ${b.c()} } else { ${a.c()} })` : `(if ${ca} { ${a.c()} } else { ${b.c()} })`; } };
      }
      case 'cond': { const c = cond(walkE(e[1], env)), a = walkE(e[2], env), b = walkE(e[3], env); unify(a.t, b.t); return { t: a.t, c: () => `(if ${c()} { ${a.c()} } else { ${b.c()} })` }; }
      case 'assign': {
        const t = e[2]; if (t[0] !== 'var') NO('assignment to a member'); const n = t[1]; const tv = env.vars.get(n); if (!tv) NO('assignment to outer variable ' + n);
        const r = walkE(e[3], env); const op = e[1];
        const sym = { '+=': 'add', '-=': 'sub', '*=': 'mul', '/=': 'div', '%=': 'mod', '&=': 'band', '|=': 'bor', '^=': 'bxor', '<<=': 'shl', '>>=': 'shr', '>>>=': 'ushr' };
        if (op === '=') { unify(tv, r.t); return { t: tv, c: () => `${id(n)} = ${r.c()}` }; }
        if (!sym[op]) NO('assignment operator ' + op);
        const cur = walkE(['var', n], env); const combined = walkE(['bin', sym[op], ['var', n], e[3]], env);
        unify(tv, combined.t); return { t: tv, c: () => `${id(n)} = ${combined.c()}` };
      }
      case 'update': {
        const t = e[3]; if (t[0] !== 'var') NO('update of a member'); const n = t[1]; const tv = env.vars.get(n); if (!tv) NO('update of outer variable'); unify(tv, 'num');
        if (!stmt) NO('++/-- used as a value'); return { t: 'num', c: () => `${id(n)} = ${id(n)} ${e[1] === '++' ? '+' : '-'} 1.0` };
      }
      case 'call': {
        const f = e[1]; if (f[0] !== 'var') NO('call of a non-name');
        const al = !env.vars.has(f[1]) && consts[f[1]]; if (al && al[0] === 'get' && al[1][0] === 'var' && al[1][1] === 'Math' && al[2][0] === 'str') return walkMcall(['mcall', ['var', 'Math'], al[2][1], e[2], false], env);
        const info = ensureFn(f[1]);
        if (e[2].length !== info.params.length) NO('argument count differs from parameters');
        const as = e[2].map((a) => { if (a[0] === 'spread') NO('spread argument'); return walkE(a, env); });
        as.forEach((a, i) => unify(a.t, info.params[i]));
        return { t: info.ret, c: () => `fn_${f[1].replace(/[^\w]/g, '_')}(${as.map(a => a.c()).join(', ')})?` };
      }
      case 'mcall': return walkMcall(e, env);
      case 'get': {
        const o = e[1], k = e[2];
        if (o[0] === 'var' && o[1] === 'Math' && k[0] === 'str' && MATH_CONST[k[1]]) return num(MATH_CONST[k[1]]);
        if (k[0] === 'str' && k[1] === 'length') { const a = walkE(o, env); unify(a.t, 'str'); return { t: 'num', c: () => `s_len(&${a.c()})` }; }
        NO('member read ' + (k[0] === 'str' ? k[1] : '[..]'));
      }
      case 'tpl': { // string-only template
        const parts = []; const strs = e[1], es = e[2].map(x => walkE(x, env)); es.forEach(r => unify(r.t, 'str'));
        return { t: 'str', c: () => { let c = `s_lit(${JSON.stringify(strs[0])})`; es.forEach((r, i) => { c = `s_cat(s_cat(${c}, ${r.c()}), s_lit(${JSON.stringify(strs[i + 1])}))`; }); return c; } };
      }
      case 'seq': NO('comma expression');
    }
    NO('expression ' + e[0]);
  }
  function walkMcall(e, env) {
    const [, recv, name, args] = e; if (e[4]) NO('optional call');
    if (typeof name !== 'string') NO('computed method');
    if (recv[0] === 'var' && recv[1] === 'Math') {
      if (LIBM.has(name)) NO('Math.' + name + ' (libm / fdlibm last-bit risk)');
      const as = args.map(a => { if (a[0] === 'spread') NO('spread'); return walkE(a, env); });
      as.forEach(a => unify(a.t, 'num'));
      if (MATH_OK[name] && as.length === 1) return { t: 'num', c: () => `${MATH_OK[name]}(${as[0].c()})` };
      if (name === 'round' && as.length === 1) return { t: 'num', c: () => `js_round(${as[0].c()})` };
      if (name === 'sign' && as.length === 1) return { t: 'num', c: () => `js_sign(${as[0].c()})` };
      if (name === 'imul' && as.length === 2) return { t: 'num', c: () => `js_imul(${as[0].c()}, ${as[1].c()})` };
      if ((name === 'min' || name === 'max') && as.length >= 1) return { t: 'num', c: () => as.map(a => a.c()).reduce((x, y) => `js_${name}(${x}, ${y})`) };
      NO('Math.' + name + '/' + as.length);
    }
    if (recv[0] === 'var' && recv[1] === 'Number' && name === 'isInteger') { const a = walkE(args[0], env); unify(a.t, 'num'); return { t: 'bool', c: () => `js_is_int(${a.c()})` }; }
    if (recv[0] === 'var' && recv[1] === 'Number' && name === 'isNaN') { const a = walkE(args[0], env); unify(a.t, 'num'); return { t: 'bool', c: () => `(${a.c()}).is_nan()` }; }
    if (recv[0] === 'var' && recv[1] === 'Number' && name === 'isFinite') { const a = walkE(args[0], env); unify(a.t, 'num'); return { t: 'bool', c: () => `(${a.c()}).is_finite()` }; }
    if (recv[0] === 'var' && recv[1] === 'String' && name === 'fromCharCode' && args.length === 1) { const a = walkE(args[0], env); unify(a.t, 'num'); return { t: 'str', c: () => `s_from_code(${a.c()})` }; }
    const r = walkE(recv, env); const as = args.map(a => { if (a[0] === 'spread') NO('spread'); return walkE(a, env); });
    const S1 = () => unify(r.t, 'str');
    if (name === 'charCodeAt' && as.length === 1) { S1(); unify(as[0].t, 'num'); return { t: 'num', c: () => `s_code_at(&${r.c()}, ${as[0].c()})` }; }
    if (name === 'charAt' && as.length === 1) { S1(); unify(as[0].t, 'num'); return { t: 'str', c: () => `s_char_at(&${r.c()}, ${as[0].c()})` }; }
    if ((name === 'slice' || name === 'substring') && (as.length === 1 || as.length === 2)) { S1(); as.forEach(a => unify(a.t, 'num')); return { t: 'str', c: () => `s_${name}(&${r.c()}, ${as[0].c()}, ${as[1] ? 'Some(' + as[1].c() + ')' : 'None'})` }; }
    if (name === 'indexOf' && as.length === 1) { S1(); unify(as[0].t, 'str'); return { t: 'num', c: () => `s_index_of(&${r.c()}, &${as[0].c()})` }; }
    if (name === 'includes' && as.length === 1) { S1(); unify(as[0].t, 'str'); return { t: 'bool', c: () => `(s_index_of(&${r.c()}, &${as[0].c()}) >= 0.0)` }; }
    NO('method ' + name);
  }
  let defsRef = {};
  return {
    print(rootName, defsIn) {
      defsRef = defsIn;
      const root = ensureFn(rootName);
      // inference done; emit
      const out = [];
      for (const n of order) {
        const info = fnInfo.get(n);
        const ps = info.params.map((t, i) => `p${i}: ${rty(t)}`).join(', ');
        const f = defs[n]; const pre = f.params.map((p, i) => `let ${id(p.pat[1])}: ${rty(info.params[i])} = p${i};`);
        // function-level locals: Rust block scoping is replaced by flat 'let mut' at the first declaration; declared names that were first declared inside a nested block must not be used outside: checked by rustc (compile error => not printable)
        const body = f.exprBody ? [info.body()] : info.body();
        out.push(`fn fn_${n.replace(/[^\w]/g, '_')}(${ps}) -> Result<${rty(info.ret)}, String> {\n${f.params.map((p, i) => `    let mut ${id(p.pat[1])}: ${rty(info.params[i])} = p${i};`).join('\n')}\n${(Array.isArray(body) ? body : [body]).map(l => '    ' + l).join('\n')}\n}`);
      }
      for (const [n, ci] of constInfo) out.push(`fn c_${n.replace(/[^\w]/g, '_')}() -> ${rty(ci.ty)} { ${ci.code()} }`);
      return { code: out.join('\n\n'), root: 'fn_' + rootName.replace(/[^\w]/g, '_'), params: root.params.map(rty), ret: rty(root.ret) };
    },
  };
}
