// ty1 TYPED printer: LW1 terms -> idiomatic typed Rust (no dynamic value type).
// Types: f64, bool, Vec<u16> (JS string, UTF-16), Vec<T>, Option<T>, named structs, () ; throws -> Result<T, JsErr>.
// Everything outside the subset throws Unprint(reason) (never guessed).
export class Unprint extends Error { }
const NO = (m) => { throw new Unprint(m); };
function unp(s) { if (s[0] !== '(' || s[s.length - 1] !== ')') return s; let d = 0; for (let i = 0; i < s.length; i++) { if (s[i] === '(') d++; else if (s[i] === ')') { d--; if (d === 0 && i < s.length - 1) return s; } } return s.slice(1, -1); }

// ---- types ----------------------------------------------------------------------------------
class TV { constructor() { this.k = null; } }
export const find = (t) => { while (t instanceof TV) { if (!t.k) return t; t = t.k; } return t; };
const isTV = (t) => find(t) instanceof TV;
const vec = (e) => ({ k: 'vec', e }), opt = (e) => ({ k: 'opt', e }), rec = (f) => ({ k: 'rec', f });
function occurs(v, t) { t = find(t); if (t === v) return true; if (typeof t === 'string') return false; if (t.e) return occurs(v, t.e); if (t.f) return [...t.f.values()].some(x => occurs(v, x)); return false; }
function unify(a, b) {
  a = find(a); b = find(b); if (a === b) return;
  if (a instanceof TV) { if (occurs(a, b)) NO('recursive type'); a.k = b; return; }
  if (b instanceof TV) { if (occurs(b, a)) NO('recursive type'); b.k = a; return; }
  if (typeof a === 'string' || typeof b === 'string') NO('type clash ' + tstr(a) + ' vs ' + tstr(b));
  if (a.k !== b.k) NO('type clash ' + tstr(a) + ' vs ' + tstr(b));
  if (a.k === 'vec' || a.k === 'opt') { unify(a.e, b.e); return; }
  if (a.k === 'rec') { for (const [n, t] of b.f) { if (a.f.has(n)) unify(a.f.get(n), t); else a.f.set(n, t); } b.f = a.f; return; }
  NO('unify');
}
export function tstr(t) { t = find(t); if (t instanceof TV) return '?'; if (typeof t === 'string') return t; if (t.k === 'vec') return 'Vec<' + tstr(t.e) + '>'; if (t.k === 'opt') return 'Option<' + tstr(t.e) + '>'; return '{' + [...t.f].map(([n, x]) => n + ':' + tstr(x)).join(',') + '}'; }
function resolved(t) { t = find(t); if (t instanceof TV) return false; if (typeof t === 'string') return true; if (t.e) return resolved(t.e); return [...t.f.values()].every(resolved); }
const isCopy = (t) => { t = find(t); return t === 'num' || t === 'bool' || t === 'date' || (t.k === 'opt' && isCopy(t.e)); };
const res = (t) => { if (!resolved(t)) NO('type not determined'); return find(t); };

// seed (observed/inferred type term) -> internal type; null when not representable
export function fromTerm(term) {
  if (term === 'num' || term === 'bool' || term === 'str') return term;
  if (term === '?') return new TV();
  if (term === 'other:Date') return 'date';
  if (term === 'undef' || term === 'null' || term === 'nil') return opt(new TV());
  if (typeof term === 'string') return null;
  if (term.vec) { const e = fromTerm(term.vec); return e && vec(e); }
  if (term.opt) { const e = fromTerm(term.opt); return e && opt(e); }
  if (term.rec) { const f = new Map(); for (const [k, v] of Object.entries(term.rec)) { const t = fromTerm(v); if (!t) return null; f.set(k, t); } return rec(f); }
  return null;
}
// ---- naming ---------------------------------------------------------------------------------
const KW = new Set('as break const continue crate else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while async await dyn abstract become box do final macro override priv typeof unsized virtual yield try s main'.split(' '));
const snake = (n) => { let r = n.replace(/[^\w]/g, '_').replace(/([a-z0-9])([A-Z])/g, '$1_$2').toLowerCase(); if (/^\d/.test(r)) r = '_' + r; return KW.has(r) ? r + '_' : r; };
const BUILTIN = new Set(['to_i32', 'to_u32', 'truthy_num', 'is_ws']);

export function makePrinter(defs, consts, opts = {}) {
  const seeds = opts.seeds || {};         // fnName -> [typeTerm|null ...]
  const fnInfo = new Map(); const order = []; const constInfo = new Map();
  const throwsMemo = new Map(); const forced = opts.forceThrows || new Set(); const needThrows = new Set();
  let defsRef = defs;
  // ---- may a function throw? (syntactic fixpoint over throw statements and calls outside try)
  function mayThrow(name, stack = new Set()) {
    if (throwsMemo.has(name)) return throwsMemo.get(name); if (stack.has(name)) return false; stack.add(name);
    const f = defs[name]; let r = forced.has(name); if (!f) return false; if (r) { stack.delete(name); return true; }
    const visit = (x, inTry) => {
      if (r || !Array.isArray(x)) return;
      if (x[0] === 'throw' && !inTry) { r = true; return; }
      if (x[0] === 'call' && x[1][0] === 'var' && defs[x[1][1]] && !inTry && mayThrow(x[1][1], stack)) { r = true; return; }
      if (x[0] === 'mcall' && x[2] === 'repeat') { r = true; return; }
      if (x[0] === 'try') { x.slice(1).forEach(y => visit(y, true)); return; }
      for (const y of x) visit(y, inTry);
    };
    visit(f.body, false); stack.delete(name); if (stack.size === 0) throwsMemo.set(name, r); return r;
  }
  function markThrows(env) { if (!env.info) NO('throw in a constant'); if (env.info.closure) NO('throw inside a callback'); if (!env.info.throws) { env.info.throws = true; needThrows.add(env.info.name); } }
  function unwrapOpt(r, prop, env) { const t = find(r.t); if (t instanceof TV || t === 'num' || t === 'str' || t === 'bool' || t.k !== 'opt') return r; markThrows(env); const o = { t: t.e, c: () => `req(${r.c()}, ${JSON.stringify(prop)})?` }; return o; }
  function ensureFn(name) {
    if (fnInfo.has(name)) return fnInfo.get(name);
    const f = defs[name]; if (!f) NO('call of unknown function ' + name);
    const info = { name, f, params: f.params.map(() => new TV()), ptype: null, ret: new TV(), retVoid: false, throws: mayThrow(name), body: null, usedNames: new Map(), seeded: false };
    fnInfo.set(name, info); order.push(name);
    walkFn(f, info);
    return info;
  }
  function ensureConst(name) {
    if (constInfo.has(name)) return constInfo.get(name);
    const e = consts[name]; if (!e && !(opts.values && name in opts.values)) NO('module value ' + name + ' not a printable constant');
    const info = { name, ty: new TV(), code: null }; constInfo.set(name, info);
    try { if (!e) throw new Unprint('no initializer'); const env = mkEnv(null); const r = walkE(e, env); unify(info.ty, r.t); info.code = r.c; info.flags = r.flags; info.src = r.src; info.lit = (e[0] === 'num' || e[0] === 'bool'); }
    catch (err) { if (!(err instanceof Unprint)) throw err; constInfo.delete(name); const vv = valueConst(name, opts.values && opts.values[name], err); constInfo.set(name, vv); return vv; }
    return info;
  }
  // constant computed by module start-up code (tables, built values): its value is read from the running library and printed as data (constant folding)
  function valueConst(name, v, err) {
    if (!opts.values || !(name in opts.values)) throw err;
    const lit = (x) => typeof x === 'number' ? (Number.isNaN(x) ? 'f64::NAN' : x === Infinity ? 'f64::INFINITY' : x === -Infinity ? 'f64::NEG_INFINITY' : Object.is(x, -0) ? '-0.0_f64' : Number.isInteger(x) && Math.abs(x) < 1e15 ? x.toFixed(1) + '_f64' : String(x) + '_f64') : typeof x === 'string' ? 's_lit(' + JSON.stringify(x) + ')' : typeof x === 'boolean' ? String(x) : null;
    if (v instanceof RegExp) {   // T3: a regex built at module start (new RegExp(...)) is read from the running library and printed as a literal
      if (/[uvdsy]/.test(v.flags)) throw err; const lit = /^[ -~]*$/.test(v.source) && !/["\\]/.test(v.source) ? `s_lit(${JSON.stringify(v.source)})` : `vec![${[...Array(v.source.length).keys()].map(i => v.source.charCodeAt(i) + 'u16').join(', ')}]`;
      return { name, ty: 'regex', code: () => `re_lit(&${lit}, ${JSON.stringify(v.flags)})`, lit: false, flags: v.flags, src: v.source };
    }
    const isNumArr = Array.isArray(v) || ArrayBuffer.isView(v);
    if (isNumArr) { const a = Array.from(v); if (a.length > 4096) throw err; const kind = a.every(x => typeof x === 'number') ? 'num' : a.every(x => typeof x === 'string') ? 'str' : null; if (!kind) throw err; return { name, ty: vec(kind), code: () => 'vec![' + a.map(lit).join(', ') + ']', lit: false }; }
    const k = typeof v === 'number' ? 'num' : typeof v === 'string' ? 'str' : typeof v === 'boolean' ? 'bool' : null; if (!k) throw err;
    return { name, ty: k, code: () => lit(v), lit: k !== 'str' };
  }
  function mkEnv(info) { return { vars: new Map(), loops: [], info, scopes: [{ declared: new Set() }], loopDepth: 0, hoisted: new Set(), pendingLabels: null }; }
  // variable record
  let uid = 0;
  function newVar(env, name, t, o = {}) { env.idMap = env.idMap || new Map(); let base = snake(name); const prevName = env.idMap.get(base); if (prevName !== undefined && prevName !== name) { let k = 2; while (env.idMap.has(base + '_c' + k)) k++; base = base + '_c' + k; } env.idMap.set(base, name); const v = { name, t, id: base + (o.suffix || ''), ref: false, mut: false, used: false, assigns: 0, inLoopAssign: false, deferred: false, ...o }; env.vars.set(name, v); return v; }
  function walkFn(f, info) {
    if (f.params.some(p => p.rest)) NO('rest parameter');
    const env = mkEnv(info); info.env = env;
    const assigned = collectAssigned(f.body);
    const seed = seeds[info.name];
    const pre = [];       // prelude lines (thunks)
    info.paramVars = [];
    f.params.forEach((p, i) => {
      let pt = info.params[i];
      if (seed && seed[i]) { try { unify(pt, seed[i]); info.seeded = true; } catch (e) { if (!(e instanceof Unprint)) throw e; } }
      if (p.pat[0] === 'pvar') {
        const v = newVar(env, p.pat[1], pt, { param: true, idx: i, def: p.def });
        v.reassigned = assigned.has(p.pat[1]);
        info.paramVars.push(v);
      } else if (p.pat[0] === 'pobj') {
        // destructured parameter: the incoming struct, fields become locals
        const sv = { name: '$p' + i, t: pt, id: 'p' + i, param: true, idx: i, used: true, assigns: 0 }; info.paramVars.push(sv);
        const fields = new Map(); const decls = [];
        for (const [k, sub] of p.pat[1]) { if (k[0] !== 'str') NO('computed destructuring key'); let q = sub, d = null; if (q[0] === 'pdef') { d = q[2]; q = q[1]; } if (q[0] !== 'pvar') NO('nested destructuring'); fields.set(k[1], new TV()); decls.push({ key: k[1], name: q[1], def: d }); }
        if (p.pat[2]) NO('object rest');
        unify(pt, rec(fields));
        for (const d of decls) { const v = newVar(env, d.name, fields.get(d.key)); v.fromStruct = { sv, key: d.key }; if (d.def) NO('destructuring default'); pre.push(() => `let ${v.id}: ${rty(v.t)} = ${fieldRead(sv, d.key, v.t)};`); v.dest = true; }
        info.paramVars[i].dests = decls;
      } else NO('param pattern ' + p.pat[0]);
    });
    info.pre = pre;
    // default params: caller-visible type is Option<T>; locals see T
    f.params.forEach((p, i) => { if (p.def) { const v = info.paramVars[i]; const dr = walkE(p.def, env); unify(v.t, dr.t); v.defThunk = dr.c; } });
    info.ptype = f.params.map((p, i) => p.def ? opt(info.paramVars[i].t) : info.params[i]);
    // hoist `var` declarations (function scope) so block-nested vars are visible after the block
    hoistVars(f.body, env);
    if (f.exprBody) { const r = walkE(f.body, env); info.ret = r.t; info.bodyE = r.c; if (find(r.t) === 'void') info.retVoid = true; return; }
    info.stmts = walkBlock(f.body, env);
    if (info.retKinds && info.retKinds.size > 1) NO('mixed return/void');
    if (!alwaysEnds(f.body)) { if (info.retSeen) NO('function can fall off the end (undefined result)'); info.retVoid = true; }
    else if (!info.retSeen) { /* only throws: result type unconstrained */ }
    if (info.retVoid) { unify(info.ret, 'void'); }
  }
  function collectAssigned(body) { const s = new Set(); const v = (x) => { if (!Array.isArray(x)) return; if (x[0] === 'assign' && x[2][0] === 'var') s.add(x[2][1]); if (x[0] === 'update' && x[3][0] === 'var') s.add(x[3][1]); if (x[0] === 'fn') return; for (const y of x) v(y); }; v(body); return s; }
  function hoistVars(body, env) {
    const names = []; const v = (x, top) => { if (!Array.isArray(x)) return; if (x[0] === 'fn' || x[0] === 'fndecl') return; if (x[0] === 'var' && x[1][0] === 'pvar') { names.push(x[1][1]); } for (const y of x) v(y); };
    // only hoist vars declared inside nested blocks / loops (top-level vars are handled in order)
    const nested = (ss, depth) => { for (const s of ss) { if (!Array.isArray(s)) continue; if (s[0] === 'var' && s[1][0] === 'pvar' && depth > 0) names.push(s[1][1]); else if (s[0] === 'multi') { for (const d of s[1]) if (d[0] === 'var' && d[1][0] === 'pvar' && depth > 0) names.push(d[1][1]); } else if (s[0] === 'block') nested(s[1], depth + 1); else if (s[0] === 'if') { nested([s[2]], depth + 1); if (s[3]) nested([s[3]], depth + 1); } else if (['while', 'dowhile'].includes(s[0])) nested([s[0] === 'while' ? s[2] : s[1]], depth + 1); else if (s[0] === 'for') { if (s[1] && s[1][0] === 'var') names.push(s[1][1][1]); nested([s[4]], depth + 1); } else if (s[0] === 'forof' || s[0] === 'forin') { if (s[1] === 'var' && s[2][0] === 'pvar') names.push(s[2][1]); nested([s[4]], depth + 1); } else if (s[0] === 'label') nested([s[2]], depth); else if (s[0] === 'try') { nested(s[1], depth + 1); if (s[3]) nested(s[3], depth + 1); if (s[4]) nested(s[4], depth + 1); } else if (s[0] === 'switch') for (const c of s[2]) nested(c[1], depth + 1); } };
    nested(body, 0);
    for (const n of new Set(names)) { if (env.vars.has(n)) continue; const v = newVar(env, n, new TV(), { deferred: true, hoisted: true }); env.hoisted.add(n); env.info.hoistList = env.info.hoistList || []; env.info.hoistList.push(v); }
  }
  function alwaysEnds(ss) { const l = ss[ss.length - 1]; if (!l) return false; if (l[0] === 'return' || l[0] === 'throw') return true; if (l[0] === 'if') return !!l[3] && alwaysEnds([l[2]]) && alwaysEnds([l[3]]); if (l[0] === 'block') return alwaysEnds(l[1]); if (l[0] === 'while' && l[1][0] === 'bool' && l[1][1] === true) return true; return false; }
  // ---- helpers for rust type text ----------------------------------------------------------
  const structs = new Map();   // key -> {name, fields}
  function structOf(t) {
    const key = [...t.f].map(([n, x]) => n + ':' + rty(x)).sort().join(',');
    if (!structs.has(key)) { const name = 'Rec' + (structs.size + 1); structs.set(key, { name, fields: [...t.f].map(([n, x]) => [n, rty(x)]) }); }
    return structs.get(key);
  }
  function rty(t) { t = res(t); if (t === 'num') return 'f64'; if (t === 'bool') return 'bool'; if (t === 'str') return 'S'; if (t === 'date') return 'JsDate'; if (t === 'regex') return 'Re'; if (t === 'void') return '()'; if (t.k === 'vec') return 'Vec<' + rty(t.e) + '>'; if (t.k === 'opt') return 'Option<' + rty(t.e) + '>'; return structOf(t).name; }
  function pty(t) { t = res(t); if (t === 'str') return '&[u16]'; if (t.k === 'vec') return '&[' + rty(t.e) + ']'; if (t.k === 'rec') return '&' + rty(t); return rty(t); }  // parameter (borrowed) type
  const fld = (n) => KW.has(snake(n)) ? snake(n) : snake(n);
  function fieldRead(sv, key, t) { const base = sv.ref ? sv.id : sv.id; const ft = res(t); const x = `${base}.${fld(key)}`; return isCopy(ft) ? x : `${x}.clone()`; }
  // read of a variable as an owned value / borrowed value
  function readVar(v, env) {
    v.used = true;
    const o = { t: v.t, c: () => { const t = res(v.t); if (isCopy(t)) return v.id; if (v.ref) return t === 'str' ? `${v.id}.to_vec()` : t.k === 'vec' ? `${v.id}.to_vec()` : `${v.id}.clone()`; return `${v.id}.clone()`; }, r: () => { const t = res(v.t); if (t === 'num' || t === 'bool' || (t.k === 'opt')) return `${v.id}`; return v.ref ? v.id : `&${v.id}`; } };
    o.v = v; return o;
  }
  // ---- statements --------------------------------------------------------------------------
  function pushScope(env) { env.scopes.push({ declared: new Set(), prev: new Map() }); }
  function popScope(env) { const sc = env.scopes.pop(); for (const [n, p] of sc.prev) { if (p === undefined) env.vars.delete(n); else env.vars.set(n, p); } }
  function mergeDecls(ss) { const out = []; for (let i = 0; i < ss.length; i++) { const d = ss[i], nx = ss[i + 1]; if ((d[0] === 'var' || d[0] === 'let') && d[1][0] === 'pvar' && d[2] === null && nx && nx[0] === 'expr' && nx[1][0] === 'assign' && nx[1][1] === '=' && nx[1][2][0] === 'var' && nx[1][2][1] === d[1][1]) { out.push([d[0], d[1], nx[1][3]]); i++; } else out.push(d); } return out; }
  function walkBlock(ss, env) { const ts = []; for (const s of flatMulti(mergeDecls(ss))) ts.push(walkS(s, env)); return () => ts.flatMap(t => t()); }
  const flatMulti = (ss) => ss.flatMap(s => s[0] === 'multi' ? s[1] : [s]);
  let lbl = 0;
  function declare(env, n, tv, o) { const sc = env.scopes[env.scopes.length - 1]; sc.prev = sc.prev || new Map(); sc.prev.set(n, env.vars.get(n)); sc.declared.add(n); return newVar(env, n, tv, o); }
  function walkS(s, env) {
    const info = env.info;
    switch (s[0]) {
      case 'empty': case 'directive': return () => [];
      case 'fndecl': return declareLocalFn(s[1], s[2], env);
      case 'let': case 'const': case 'var': {
        if (s[1][0] === 'pobj' && s[2]) return walkDestructDecl(s, env);
        if (s[1][0] === 'parr' && s[2]) return walkArrDestruct(s, env);
        if (s[1][0] === 'pvar' && s[2] && s[2][0] === 'fn' && !env.hoisted.has(s[1][1])) return declareLocalFn(s[1][1], s[2][1], env);
        if (s[1][0] !== 'pvar') NO('destructuring declaration ' + s[1][0]);
        const n = s[1][1]; const hv = env.hoisted.has(n) && s[0] === 'var' ? env.vars.get(n) : null;
        if (s[2] === null) {
          if (hv) return () => [];
          const tv = new TV(); const v = declare(env, n, tv, { deferred: true });
          return () => [`let ${v.mut || v.assigns > 1 || v.inLoopAssign ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)};`];
        }
        const r = walkE(s[2], env);
        if (hv) { unify(hv.t, r.t); hv.assigns++; if (env.loopDepth > 0) hv.inLoopAssign = true; return () => [`${hv.id} = ${unp(r.c())};`]; }
        const sc = env.scopes[env.scopes.length - 1];
        if (sc.declared.has(n)) { const v0 = env.vars.get(n); unify(v0.t, r.t); v0.assigns++; v0.mut = true; return () => [`${v0.id} = ${r.c()};`]; }
        const tv = new TV(); unify(tv, r.t); const v = declare(env, n, tv, { suffix: '' });
        return () => [`let ${v.mut ? 'mut ' : ''}${v.used || v.mut ? '' : '_'}${v.id}: ${rty(v.t)} = ${unp(r.c())};`];
      }
      case 'expr': { const r = walkEffect(s[1], env); return () => r(); }
      case 'return': {
        info.retSeen = true;
        if (!s[1]) { info.retKinds = info.retKinds || new Set(); info.retKinds.add('void'); info.retVoid = true; unify(info.ret, 'void'); return () => [info.throws ? 'return Ok(());' : 'return;']; }
        info.retKinds = info.retKinds || new Set(); info.retKinds.add('val');
        const r = walkE(s[1], env); unify(info.ret, r.t); return () => [info.throws ? `return Ok(${unp(r.c())});` : `return ${unp(r.c())};`];
      }
      case 'throw': {
        const e = s[1]; if (!(e[0] === 'new' && e[1][0] === 'var' && /^(Error|TypeError|RangeError|SyntaxError)$/.test(e[1][1]))) NO('throw of a non-error value');
        const cls = e[1][1]; let msg = null; if (e[2].length === 1) { const m = walkE(e[2][0], env); msg = coerceStr(m); } else if (e[2].length === 0) msg = { c: () => 's_lit("")' }; else NO('throw args');
        return () => [`return Err(JsErr { class: ${JSON.stringify(cls)}, msg: ${msg.c()} });`];
      }
      case 'if': {
        const fold = foldCond(s[1], env);
        if (fold !== null) { const b = walkS(fold ? s[2] : (s[3] || ['empty']), env); return () => ['{', ...b(), '}']; }
        const c = cond(walkE(s[1], env)); const a = walkS(s[2], env); const b = s[3] ? walkS(s[3], env) : null;
        return () => [`if ${unp(c())} {`, ...a(), b ? '} else {' : '', ...(b ? b() : []), '}'].filter(x => x !== '');
      }
      case 'block': { pushScope(env); const b = walkBlock(s[1], env); popScope(env); return () => ['{', ...b(), '}']; }
      case 'while': case 'dowhile': {
        const id0 = lbl++; const lp = { brk: `'l${id0}`, cont: `'c${id0}`, labels: env.pendingLabels || [], isWhile: s[0] === 'while' }; env.pendingLabels = null;
        env.loops.push(lp); env.loopDepth++;
        const c = s[0] === 'while' ? cond(walkE(s[1], env)) : cond(walkE(s[2], env)); const b = walkS(s[0] === 'while' ? s[2] : s[1], env);
        env.loops.pop(); env.loopDepth--;
        if (s[0] === 'while') return () => unp(c()) === 'true' ? [`${lp.brk}: loop {`, ...b(), '}'] : [`${lp.brk}: while ${unp(c())} {`, ...b(), '}'];
        return () => [`${lp.brk}: loop {`, `${lp.cont}: {`, ...b(), '}', `if !(${c()}) { break; }`, '}'];
      }
      case 'for': {
        const id0 = lbl++; const lp = { brk: `'l${id0}`, cont: `'c${id0}`, labels: env.pendingLabels || [] }; env.pendingLabels = null;
        pushScope(env);
        const init = s[1] ? (s[1][0] === 'multi' ? s[1][1].map(x => walkS(x, env)) : [walkS(s[1], env)]) : [];
        env.loops.push(lp); env.loopDepth++;
        const c = s[2] ? cond(walkE(s[2], env)) : null; const b = walkS(s[4], env); const u = s[3] ? walkEffect(s[3], env) : null;
        env.loops.pop(); env.loopDepth--; popScope(env);
        return () => lp.usedCont ? ['{', ...init.flatMap(t => t()), `${lp.brk}: loop {`, c ? `if !(${c()}) { break; }` : '', `${lp.cont}: {`, ...b(), '}', ...(u ? u() : []), '}', '}'].filter(x => x !== '') : ['{', ...init.flatMap(t => t()), `${lp.brk}: ${c ? 'while ' + unp(c()) : 'loop'} {`, ...b(), ...(u ? u() : []), '}', '}'];
      }
      case 'forof': {
        if (s[2][0] !== 'pvar') NO('for-of pattern'); const id0 = lbl++; const lp = { brk: `'l${id0}`, cont: `'c${id0}`, labels: env.pendingLabels || [] }; env.pendingLabels = null;
        const it = walkE(s[3], env); const et = new TV(); unify(it.t, vec(et));
        pushScope(env); const v = declare(env, s[2][1], et, {}); env.loops.push(lp); env.loopDepth++; const b = walkS(s[4], env); env.loops.pop(); env.loopDepth--; popScope(env);
        return () => [`${lp.brk}: for ${v.mut ? 'mut ' : ''}${v.used ? '' : '_'}${v.id} in ${it.r ? it.r() : '&' + it.c()}.iter().cloned() {`, `${lp.cont}: {`, ...b(), '}', '}'];
      }
      case 'label': { env.pendingLabels = [...(env.pendingLabels || []), s[1]]; const inner = walkS(s[2], env); env.pendingLabels = null; return inner; }
      case 'break': case 'continue': {
        let lp; if (s[1] === null) lp = env.loops[env.loops.length - 1]; else lp = [...env.loops].reverse().find(l => l.labels.includes(s[1]));
        if (!lp) NO('break/continue target');
        if (s[0] === 'continue') lp.usedCont = true; return () => [s[0] === 'break' ? `break ${lp.brk};` : (lp.isWhile ? `continue ${lp.brk};` : `break ${lp.cont};`)];
      }
    }
    NO('statement ' + s[0]);
  }
  function declareLocalFn(name, fd, env) {
    if (fd.params.some(p => p.rest || p.def || p.pat[0] !== 'pvar')) NO('nested function parameter pattern');
    const ptys = fd.params.map(() => new TV());
    const v = declare(env, name, new TV(), {}); v.t = 'void';
    const fc = makeClosure(fd, env, ptys); fc.ptys = ptys; v.fc = fc;
    return () => [`let mut ${v.id} = ${fc.emit()};`];
  }
  function walkArrDestruct(s, env) {
    const pat = s[1]; if (pat[2]) NO('array rest pattern');
    const r = walkE(s[2], env); const et = new TV(); unify(r.t, vec(et)); const tmp = '_d' + (lbl++); const vs = [];
    pat[1].forEach((p, i) => { if (p === null) return; if (p[0] !== 'pvar') NO('nested or default array destructuring'); vs.push({ i, v: declare(env, p[1], opt(et), {}) }); });
    return () => [`let ${tmp}: ${rty(r.t)} = ${unp(r.c())};`, ...vs.map(({ i, v }) => `let ${v.mut ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)} = v_index(&${tmp}, ${i}.0_f64);`)];
  }
  function walkDestructDecl(s, env) {
    const r = walkE(s[2], env); const pat = s[1]; if (pat[2]) NO('object rest'); const fields = new Map(); const decls = [];
    for (const [k, sub] of pat[1]) { if (k[0] !== 'str') NO('computed key'); if (sub[0] !== 'pvar') NO('nested destructuring/default'); const t = new TV(); fields.set(k[1], t); decls.push([k[1], sub[1], t]); }
    unify(r.t, rec(fields)); const tmp = '_d' + (lbl++); const vs = decls.map(([k, n, t]) => ({ k, v: declare(env, n, t, {}) }));
    return () => [`let ${tmp} = ${r.c()};`, ...vs.map(({ k, v }) => `let ${v.mut ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)} = ${isCopy(v.t) ? `${tmp}.${fld(k)}` : `${tmp}.${fld(k)}.clone()`};`)];
  }
  // typeof-guard folding: when the operand's type is already known the test is a constant
  function typeofName(t) { t = find(t); if (t instanceof TV) return null; if (t === 'num') return 'number'; if (t === 'str') return 'string'; if (t === 'bool') return 'boolean'; if (t === 'date' || t.k === 'vec' || t.k === 'rec') return 'object'; return null; }
  function foldCond(e, env) {       // -> true/false/null
    if (e[0] === 'bin' && ['seq', 'sne', 'leq', 'lne'].includes(e[1])) {
      let a = e[2], b = e[3]; if (b[0] === 'un' && b[1] === 'typeof') [a, b] = [b, a];
      if (a[0] === 'un' && a[1] === 'typeof' && b[0] === 'str') { const x = tryType(a[2], env); if (x === null) return null; const n = typeofName(x); if (n === null) return null; const eq = n === b[1]; return (e[1] === 'seq' || e[1] === 'leq') ? eq : !eq; }
      if (a[0] === 'un' && a[1] === 'typeof' && b[0] === 'un' && b[1] === 'typeof') { const x = tryType(a[2], env), y = tryType(b[2], env); if (x === null || y === null) return null; const n = typeofName(x), m = typeofName(y); if (n === null || m === null) return null; return (e[1] === 'seq' || e[1] === 'leq') ? n === m : n !== m; }
    }
    if (e[0] === 'bin' && ['seq', 'sne'].includes(e[1])) {     // T3: strict equality between known, different types is a constant (domain from the intended types)
      const pa = probeTy(e[2], env), pb = probeTy(e[3], env);
      if (pa !== null && pb !== null) { const ba = pa.k === 'opt' ? find(pa.e) : pa, bb = pb.k === 'opt' ? find(pb.e) : pb; const prim = (x) => x === 'num' || x === 'str' || x === 'bool';
        const nilA = e[2][0] === 'undef' || e[2][0] === 'null', nilB = e[3][0] === 'undef' || e[3][0] === 'null';
        let neverEq = false;
        if (nilA || nilB) { const o = nilA ? pb : pa; if (prim(o)) neverEq = true; }
        else if (prim(ba) && prim(bb) && ba !== bb) neverEq = true;
        if (neverEq) return e[1] === 'seq' ? false : true; }
    }
    if (e[0] === 'un' && e[1] === 'not') { const f = foldCond(e[2], env); return f === null ? null : !f; }
    if (e[0] === 'and') { const a = foldCond(e[1], env); if (a === false) return false; if (a === true) return foldCond(e[2], env); return null; }
    if (e[0] === 'or') { const a = foldCond(e[1], env); if (a === true) return true; if (a === false) return foldCond(e[2], env); return null; }
    return null;
  }
  function probeTy(e, env) {        // type of a simple operand without side effects, or null
    if (e[0] === 'str') return 'str'; if (e[0] === 'num') return 'num'; if (e[0] === 'bool') return 'bool'; if (e[0] === 'undef' || e[0] === 'null') return opt(new TV());
    if (e[0] === 'var') { if (env.vars.has(e[1])) { const t = find(env.vars.get(e[1]).t); return t instanceof TV ? null : (t.k === 'opt' && find(t.e) instanceof TV ? null : t); }
      const c = consts[e[1]]; if (!defsRef[e[1]] && c && (c[0] === 'str' || c[0] === 'num' || c[0] === 'bool')) return c[0]; }
    return null;
  }
  function tryType(e, env) { if (e[0] === 'var' && env.vars.has(e[1])) { const t = find(env.vars.get(e[1]).t); return t instanceof TV ? null : t; } return null; }
  function condRes(r) { return cond(r); }
  function cond(r) {
    return () => {
      const t = res(r.t); const c = r.c();
      if (t === 'bool') return c; if (t === 'date') return `{ let _ = ${c}; true }`; if (t === 'num') return `truthy_num(${c})`; if (t === 'str') return `!(${c}).is_empty()`;
      if (t.k === 'vec' || t.k === 'rec') return `{ let _ = ${c}; true }`;
      if (t.k === 'opt') { const it = find(t.e); if (it === 'bool') return `(${c} == Some(true))`; if (it === 'num') return `${c}.is_some_and(truthy_num)`; if (it === 'str') return `${c}.is_some_and(|x| !x.is_empty())`; return `${c}.is_some()`; }
      NO('truthiness of ' + tstr(t));
    };
  }
  function walkEffect(e, env) {
    if (e[0] === 'assign' || e[0] === 'update') { const r = walkE(e, env, true); return () => [r.c() + ';']; }
    if (e[0] === 'seq') { const ts = e[1].map(x => walkEffect(x, env)); return () => ts.flatMap(t => t()); }
    if (e[0] === 'call' || e[0] === 'mcall') { const r = walkE(e, env, true); return () => [r.stmt ? r.stmt() : `let _ = ${r.c()};`]; }
    NO('expression statement ' + e[0]);
  }
  // ---- expressions: {t, c(): owned rust code, r?(): borrowed form}
  function coerceStr(x) {          // JS ToString for string building
    const o = { t: 'str', r: () => (res(x.t) === 'str' && x.r) ? x.r() : '&' + o.c(), c: () => { const t = res(x.t); const c = x.c(); if (t === 'str') return c; if (t === 'num') return `js_num_to_str(${c})`; if (t === 'bool') return `s_lit(if ${c} { "true" } else { "false" })`; if (t.k === 'opt') { const it = find(t.e); if (it === 'str') return `${c}.unwrap_or_else(|| s_lit("undefined"))`; if (it === 'num') return `${c}.map_or_else(|| s_lit("undefined"), js_num_to_str)`; } NO('ToString of ' + tstr(t)); } }; return o;
  }
  function asNum(x) {
    const t = find(x.t); if (t instanceof TV) { unify(t, 'num'); return x; } if (t === 'num') return x;
    if (t.k === 'opt') { const it = find(t.e); if (it instanceof TV) unify(it, 'num'); if (find(t.e) === 'num') return { t: 'num', c: () => `${x.c()}.unwrap_or(f64::NAN)` }; }
    NO('number expected, found ' + tstr(t));
  }
  const negate = (x) => { x = unp(x); if (x.startsWith('!(') && x.endsWith(').is_empty()')) { let d = 0, close = -1; for (let i = 1; i < x.length; i++) { if (x[i] === '(') d++; else if (x[i] === ')') { d--; if (d === 0) { close = i; break; } } } if (close === x.length - '.is_empty()'.length - 1) return '(' + x.slice(2, close) + ').is_empty()'; } if (x.startsWith('!(') && x.endsWith(')')) { let d = 0, ok = true; for (let i = 1; i < x.length; i++) { if (x[i] === '(') d++; else if (x[i] === ')') { d--; if (d === 0 && i < x.length - 1) { ok = false; break; } } } if (ok) return x.slice(2, -1); } return '!(' + x + ')'; };
  const num = (c) => ({ t: 'num', c: () => c });
  function walkE(e, env, stmt = false) {
    switch (e[0]) {
      case 'num': { const x = e[1]; const v = x === 'NaN' ? NaN : x === 'Infinity' ? Infinity : x === '-Infinity' ? -Infinity : x === '-0' ? -0 : x; if (Number.isNaN(v)) return num('f64::NAN'); if (v === Infinity) return num('f64::INFINITY'); if (v === -Infinity) return num('f64::NEG_INFINITY'); if (Object.is(v, -0)) return num('-0.0_f64'); let s = Number.isInteger(v) && Math.abs(v) < 1e15 ? v.toFixed(1) : String(v); if (!/^-?[\d.]+(e[+-]?\d+)?$/.test(s)) NO('number literal'); if (s.includes('e') && !s.includes('.')) s = s.replace('e', '.0e'); return num(v < 0 ? `(${s}_f64)` : `${s}_f64`); }
      case 'bool': return { t: 'bool', c: () => String(e[1]) };
      case 'str': { const t = e[1]; const simple = /^[\x20-\x7e]*$/.test(t) && !/["\\]/.test(t); const lit = simple ? `s_lit("${t}")` : `vec![${[...Array(t.length).keys()].map(i => t.charCodeAt(i) + 'u16').join(', ')}]`; return { t: 'str', c: () => lit, r: () => simple ? `&s_lit("${t}")` : `&${lit}`, lit: t }; }
      case 'undef': { return { t: opt(new TV()), c: () => 'None' }; }
      case 'null': { return { t: opt(new TV()), c: () => 'None' }; }
      case 'var': {
        const n = e[1]; if (env.vars.has(n)) return readVar(env.vars.get(n), env);
        if (n === 'undefined') return { t: opt(new TV()), c: () => 'None' };
        if (defsRef[n]) NO('function used as a value');
        const ci = ensureConst(n); return { t: ci.ty, flags: ci.flags, src: ci.src, c: () => ci.lit ? `C_${n.replace(/[^\w]/g, '_').toUpperCase()}` : `c_${snake(n)}()` };
      }
      case 'un': {
        if (e[1] === 'typeof') { const a = walkE(e[2], env); return { t: 'str', c: () => { const t = res(a.t); if (t.k === 'opt') NO('typeof of an optional value'); const n = typeofName(t); if (!n) NO('typeof'); return `s_lit("${n}")`; } }; }
        const a = walkE(e[2], env);
        if (e[1] === 'neg') { const x = asNum(a); return { t: 'num', c: () => `(-${x.c()})` }; }
        if (e[1] === 'pos') return asNum(a);
        if (e[1] === 'not') { const c = cond(a); return { t: 'bool', c: () => negate(c()) }; }
        if (e[1] === 'bitnot') { const x = asNum(a); return { t: 'num', c: () => `js_bnot(${x.c()})` }; }
        if (e[1] === 'void') NO('void'); NO('unary ' + e[1]);
      }
      case 'bin': return walkBin(e, env);
      case 'and': case 'or': {
        const f = foldCond(e, env); if (f !== null) return { t: 'bool', c: () => String(f) };
        const a = walkE(e[1], env), b = walkE(e[2], env); const ta = find(a.t);
        // `opt || T` : value of T when the left side is absent/falsy
        if (e[0] === 'or' && !(ta instanceof TV) && ta.k === 'opt') { unify(ta.e, b.t); const it = find(ta.e); return { t: b.t, c: () => `(match ${a.c()} { Some(v) if ${truthyOf(it, 'v')} => v, _ => ${b.c()} })` }; }
        if (e[0] === 'or' && !(ta instanceof TV) && (ta === 'str' || ta === 'num') && find(b.t) instanceof TV) { unify(a.t, b.t); }
        unify(a.t, b.t); const t = a.t;
        return { t, c: () => { const T = res(t); if (T === 'bool') { const ca0 = a.c(), cb0 = b.c(); if (e[0] === 'and' && ca0 === 'true') return cb0; if (e[0] === 'or' && ca0 === 'false') return cb0; return `(${ca0} ${e[0] === 'and' ? '&&' : '||'} ${cb0})`; } const ca = cond({ t, c: () => 'v' })(); return e[0] === 'and' ? `{ let v = ${a.c()}; if ${ca} { ${b.c()} } else { v } }` : `{ let v = ${a.c()}; if ${ca} { v } else { ${b.c()} } }`; } };
      }
      case 'nullish': { const a = walkE(e[1], env), b = walkE(e[2], env); const ta = find(a.t); if (ta instanceof TV) { unify(ta, opt(b.t)); } else if (ta.k !== 'opt') return a; unify(find(a.t).e, b.t); return { t: b.t, c: () => `${a.c()}.unwrap_or_else(|| ${b.c()})` }; }
      case 'cond': {
        const f = foldCond(e[1], env);
        if (f !== null) return walkE(f ? e[2] : e[3], env);
        const c = cond(walkE(e[1], env)), a = walkE(e[2], env), b = walkE(e[3], env); unify(a.t, b.t); return { t: a.t, c: () => `if ${c()} { ${a.c()} } else { ${b.c()} }` };
      }
      case 'assign': return walkAssign(e, env, stmt);
      case 'update': {
        const t = e[3];
        if (t[0] === 'var') { const v = env.vars.get(t[1]); if (!v) NO('update of outer variable'); unify(v.t, 'num'); v.mut = true; v.used = true; v.assigns++; if (env.loopDepth > 0) v.inLoopAssign = true;
          if (stmt) return { t: 'num', c: () => `${v.id} += 1.0`.replace('+=', e[1] === '++' ? '+=' : '-=') };
          if (e[2]) return { t: 'num', c: () => `{ ${v.id} ${e[1] === '++' ? '+=' : '-='} 1.0; ${v.id} }` };
          return { t: 'num', c: () => `{ let old = ${v.id}; ${v.id} ${e[1] === '++' ? '+=' : '-='} 1.0; old }` }; }
        NO('update of a member');
      }
      case 'call': return walkCall(e, env, stmt);
      case 'mcall': return walkMcall(e, env, stmt);
      case 'get': return walkGet(e, env);
      case 'tpl': { const es = e[2].map(x => coerceStr(walkE(x, env))); return { t: 'str', c: () => { let c = `s_lit(${JSON.stringify(e[1][0])})`; es.forEach((r, i) => { c = `s_cat(&s_cat(&${c}, ${r.r()}), &s_lit(${JSON.stringify(e[1][i + 1])}))`; }); return c; } }; }
      case 'arr': {
        const et = new TV(); const items = e[1].map(x => { if (x[0] === 'spread' || x[0] === 'hole') NO('array spread/hole'); const r = walkE(x, env); unify(et, r.t); return r; });
        return { t: vec(et), c: () => `vec![${items.map(i => i.c()).join(', ')}]` };
      }
      case 'obj': {
        const f = new Map(); const items = [];
        for (const p of e[1]) { if (p[0] !== 'kv' || p[1][0] !== 'str' || p[3] === 'computed') NO('object member kind'); const r = walkE(p[2], env); f.set(p[1][1], r.t); items.push([p[1][1], r]); }
        const t = rec(f); return { t, c: () => { const st = structOf(res(t)); return `${st.name} { ${items.map(([k, r]) => `${fld(k)}: ${r.c()}`).join(', ')} }`; } };
      }
      case 'regex': { const src = e[1], fl = e[2]; if (/[uvd]/.test(fl)) NO('regex flag u/v/d'); const lit = s16lit(src); return { t: 'regex', flags: fl, src, c: () => `re_lit(&${lit}, ${JSON.stringify(fl)})` }; }
      case 'new': {
        if (e[1][0] === 'var' && e[1][1] === 'Date' && !env.vars.has('Date')) {
          const as = e[2].map(x => { if (x[0] === 'spread') NO('spread'); return walkE(x, env); });
          if (as.length === 0) return { t: 'date', c: () => 'JsDate::now()' };
          if (as.length === 1) { const a = as[0], ta = find(a.t);
            if (ta === 'date') return a;
            if (ta === 'str') NO('new Date(string): V8 date-string parsing not ported');
            const x = asNum(a); return { t: 'date', c: () => `JsDate::new(${unp(x.c())})` }; }
          NO('new Date with several arguments');
        }
        NO('expression new');
      }
      case 'seq': NO('comma expression');
    }
    NO('expression ' + e[0]);
  }
  const s16lit = (t) => /^[ -~]*$/.test(t) && !/["\\]/.test(t) ? `s_lit(${JSON.stringify(t)})` : `vec![${[...Array(t.length).keys()].map(i => t.charCodeAt(i) + 'u16').join(', ')}]`;
  const truthyOf = (it, v) => it === 'num' ? `truthy_num(${v})` : it === 'str' ? `!${v}.is_empty()` : it === 'bool' ? v : 'true';
  function walkGet(e, env) {
    const o = e[1], k = e[2]; if (e[3]) NO('optional chaining');
    if (o[0] === 'var' && o[1] === 'Math' && k[0] === 'str') { const C = { PI: 'std::f64::consts::PI', E: 'std::f64::consts::E', LN2: 'std::f64::consts::LN_2', LN10: 'std::f64::consts::LN_10', SQRT2: 'std::f64::consts::SQRT_2' }; if (C[k[1]]) return num(C[k[1]]); }
    if (k[0] === 'str' && k[1] === 'length') {
      const a = unwrapOpt(walkE(o, env), 'length', env); const t = find(a.t);
      if (t instanceof TV) NO('.length on an undetermined type');
      if (t === 'str') return { t: 'num', c: () => `s_len(${a.r ? a.r() : '&' + a.c()})` };
      if (t.k === 'vec') return { t: 'num', c: () => `((${a.r ? a.r() : "&" + a.c()}).len() as f64)` };
      NO('.length of ' + tstr(t));
    }
    if (k[0] === 'str') {   // struct field read
      const a = unwrapOpt(walkE(o, env), k[1], env); const ft = new TV(); unify(a.t, rec(new Map([[k[1], ft]])));
      return { t: ft, c: () => { const base = a.v ? a.v.id : `(${a.c()})`; const t = res(ft); return isCopy(t) ? `${base}.${fld(k[1])}` : `${base}.${fld(k[1])}.clone()`; }, r: a.v ? () => `&${a.v.id}.${fld(k[1])}` : undefined };
    }
    // computed index
    const a = walkE(o, env), i = asNum(walkE(k, env)); const t = find(a.t);
    if (t instanceof TV) NO('index on an undetermined type');
    if (t === 'str') return { t: opt('str'), c: () => `s_index(${a.r ? a.r() : '&' + a.c()}, ${unp(i.c())})` };
    if (t.k === 'vec') { const et = find(t.e); if (!(et instanceof TV) && et.k === 'opt') return { t: t.e, c: () => `v_index(${a.r ? a.r() : '&' + a.c()}, ${unp(i.c())}).flatten()` }; return { t: opt(t.e), c: () => `v_index(${a.r ? a.r() : '&' + a.c()}, ${unp(i.c())})` }; }
    NO('index of ' + tstr(t));
  }
  function walkBin(e, env) {
    const op = e[1];
    const f = foldCond(e, env); if (f !== null) return { t: 'bool', c: () => String(f) };
    const a = walkE(e[2], env), b = walkE(e[3], env);
    const NUMOPS = { sub: '-', mul: '*', div: '/', mod: '%' }; const BIT = { band: 'js_band', bor: 'js_bor', bxor: 'js_bxor', shl: 'js_shl', shr: 'js_shr', ushr: 'js_ushr' };
    if (NUMOPS[op]) { const x = asNum(a), y = asNum(b); return { t: 'num', c: () => `(${x.c()} ${NUMOPS[op]} ${y.c()})` }; }
    if (BIT[op]) { const x = asNum(a), y = asNum(b); return { t: 'num', c: () => `${BIT[op]}(${x.c()}, ${y.c()})` }; }
    if (op === 'add') {
      const ta = find(a.t), tb = find(b.t);
      if (ta === 'str' || tb === 'str' || (ta instanceof TV && tb instanceof TV && false)) { const x = coerceStr(a), y = coerceStr(b); return { t: 'str', c: () => `s_cat(${x.r()}, ${y.r()})` }; }
      if (ta instanceof TV && tb instanceof TV) { unify(ta, tb); return { t: a.t, c: () => res(a.t) === 'str' ? `s_cat(&${a.c()}, &${b.c()})` : res(a.t) === 'num' ? `(${a.c()} + ${b.c()})` : NO('+ on ' + tstr(a.t)) }; }
      const optNum = (x) => !(x instanceof TV) && x.k === 'opt' && find(x.e) === 'num';
      if ((optNum(ta) && (tb === 'num' || optNum(tb))) || (optNum(tb) && ta === 'num')) { const x = asNum(a), y = asNum(b); return { t: 'num', c: () => `(${x.c()} + ${y.c()})` }; }
      if (ta === 'num' || tb === 'num' || ta instanceof TV || tb instanceof TV) { const x = asNum(a), y = asNum(b); return { t: 'num', c: () => `(${x.c()} + ${y.c()})` }; }
      NO('+ on ' + tstr(ta));
    }
    if (['lt', 'le', 'gt', 'ge'].includes(op)) {
      const rel = { lt: '<', le: '<=', gt: '>', ge: '>=' }[op]; const ta = find(a.t), tb = find(b.t);
      if (ta === 'str' && tb === 'str') return { t: 'bool', c: () => `(${a.c()} ${rel} ${b.c()})` };
      if (ta instanceof TV && tb === 'str') { unify(ta, 'str'); return { t: 'bool', c: () => `(${a.c()} ${rel} ${b.c()})` }; }
      const x = asNum(a), y = asNum(b); return { t: 'bool', c: () => `${x.c()} ${rel} ${y.c()}` };
    }
    if (['seq', 'sne', 'leq', 'lne'].includes(op)) {
      const eq = op === 'seq' || op === 'leq'; const ta = find(a.t), tb = find(b.t);
      // comparisons with undefined / null
      const isNil = (x) => x.nilLit;
      if ((op === 'seq' || op === 'sne') && (e[2][0] === 'null' || e[3][0] === 'null')) NO('strict test against null (typed Option cannot tell null from undefined)');
      if (e[2][0] === 'undef' || e[2][0] === 'null' || e[3][0] === 'undef' || e[3][0] === 'null') {
        const other = (e[2][0] === 'undef' || e[2][0] === 'null') ? b : a; const to = find(other.t);
        if (to instanceof TV) unify(to, opt(new TV()));
        return { t: 'bool', c: () => { const t2 = res(other.t); if (t2.k === 'opt') return `${other.c()}.${eq ? 'is_none' : 'is_some'}()`; return eq ? 'false' : 'true'; } };
      }
      if (ta instanceof TV || tb instanceof TV) unify(a.t, b.t); else if (ta !== tb) { if (find(ta).k === 'opt' && find(ta).e === tb) { } else if (find(tb).k === 'opt' && find(tb).e === ta) { } else if (op === 'seq' || op === 'sne') { return { t: 'bool', c: () => eq ? 'false' : 'true' }; } else NO('loose equality across types'); }
      return { t: 'bool', c: () => { const T = res(a.t), U = res(b.t); if (T.k === 'vec' || T.k === 'rec') NO('identity comparison of objects'); if (T.k === 'opt' && U !== T && !(U.k === 'opt')) return `(${a.c()} ${eq ? '==' : '!='} Some(${b.c()}))`; if (U.k === 'opt' && !(T.k === 'opt')) return `(Some(${a.c()}) ${eq ? '==' : '!='} ${b.c()})`; return `(${a.c()} ${eq ? '==' : '!='} ${b.c()})`; } };
    }
    NO('binary ' + op + (op === 'pow' ? ' (V8 pow differs from libm in the last bit)' : ''));
  }
  function walkAssign(e, env, stmt) {
    const t = e[2]; const op = e[1];
    if (t[0] === 'get') {      // struct field
      if (t[2][0] !== 'str' || op !== '=') NO('assignment to a member'); const o = walkE(t[1], env); if (!o.v) NO('field assignment on a temporary'); o.v.mut = true;
      const r = walkE(e[3], env); const ft = new TV(); unify(o.t, rec(new Map([[t[2][1], ft]]))); unify(ft, r.t); return { t: 'void', c: () => `${o.v.id}.${fld(t[2][1])} = ${r.c()}` };
    }
    if (t[0] !== 'var') NO('assignment target ' + t[0]); const n = t[1]; const v = env.vars.get(n); if (!v) NO('assignment to outer variable ' + n);
    v.mut = true; v.assigns++; if (env.loopDepth > 0) v.inLoopAssign = true;
    if (v.param && !v.reassignedSet) { v.reassignedSet = true; v.reassigned = true; }
    const sym = { '+=': 'add', '-=': 'sub', '*=': 'mul', '/=': 'div', '%=': 'mod', '&=': 'band', '|=': 'bor', '^=': 'bxor', '<<=': 'shl', '>>=': 'shr', '>>>=': 'ushr' };
    if (op === '=') {
      const r = walkE(e[3], env);
      // `x = x || {}` style defaulting of an optional value
      unify(v.t, r.t); return { t: v.t, c: () => `${v.id} = ${r.c()}`, stmt: () => `${v.id} = ${r.c()};` };
    }
    if (op === '||=' || op === '&&=' || op === '??=') NO('assignment operator ' + op);
    if (!sym[op]) NO('assignment operator ' + op);
    const combined = walkBin(['bin', sym[op], ['var', n], e[3]], env);
    unify(v.t, combined.t); return { t: v.t, c: () => `${v.id} = ${combined.c()}` };
  }
  function argRef(a, t) { const T = res(t); if (T === 'str' || T.k === 'vec' || T.k === 'rec') return a.r ? a.r() : `&${a.c()}`; return a.c(); }
  function walkCall(e, env, stmt) {
    const f = e[1]; if (f[0] !== 'var') NO('call of a non-name'); const n = f[1];
    if (env.vars.has(n)) {
      const lv = env.vars.get(n); if (!lv.fc) NO('call of a local value');
      if (e[2].length !== lv.fc.nparams) NO('local function called with another number of arguments');
      const as = e[2].map((a) => { if (a[0] === 'spread') NO('spread argument'); return walkE(a, env); }); lv.used = true;
      lv.fc.ptys.forEach((pt, i) => unify(pt, as[i].t));
      return { t: lv.fc.ret, c: () => `${lv.id}(${as.map(a => unp(a.c())).join(', ')})`, stmt: () => `let _ = ${lv.id}(${as.map(a => unp(a.c())).join(', ')});` };
    }
    const al = consts[n]; if (al && al[0] === 'get' && al[1][0] === 'var' && al[1][1] === 'Math' && al[2][0] === 'str') return walkMcall(['mcall', ['var', 'Math'], al[2][1], e[2], false], env, stmt);
    if (!defsRef[n]) {
      const as = e[2].map(a => { if (a[0] === 'spread') NO('spread argument'); return walkE(a, env); });
      if (n === 'isNaN' && as.length === 1) { const x = asNum(as[0]); return { t: 'bool', c: () => `(${x.c()}).is_nan()` }; }
      if (n === 'String' && as.length === 1) return coerceStr(as[0]);
      if (n === 'Number' && as.length === 1) { if (find(as[0].t) instanceof TV) unify(as[0].t, 'num'); const t = find(as[0].t); if (t === 'num') return as[0]; if (t === 'bool') return { t: 'num', c: () => `(${as[0].c()} as u8 as f64)` }; NO('Number() of ' + tstr(t)); }
      if (n === 'parseInt' && (as.length === 1 || as.length === 2)) { unify(as[0].t, 'str'); const rx = as[1] ? asNum(as[1]) : null; return { t: 'num', c: () => `js_parse_int(${argRef(as[0], 'str')}, ${rx ? rx.c() : '0.0'})` }; }
      NO('call of unknown function ' + n);
    }
    const info = ensureFn(n); if (env.info.closure && info.throws) NO('call of a throwing function inside a callback');
    if (e[2].length > info.f.params.length) NO('more arguments than parameters');
    const as = e[2].map((a) => { if (a[0] === 'spread') NO('spread argument'); return walkE(a, env); });
    const cargs = [];
    for (let i = 0; i < info.f.params.length; i++) {
      const pt = info.ptype[i]; const a = as[i];
      if (!a) { if (info.f.params[i].def) { cargs.push(() => 'None'); continue; } unify(pt, opt(new TV())); cargs.push(() => 'None'); continue; }
      if (info.f.params[i].def) { const ta = find(a.t); if (!(ta instanceof TV) && ta.k === 'opt') unify(pt, a.t); else { unify(find(pt).e, a.t); cargs.push(() => `Some(${unp(argRef(a, find(pt).e))})`); continue; } }
      else unify(pt, a.t);
      cargs.push(() => unp(argRef(a, pt)));
    }
    const rt = info.ret;
    return { t: rt, c: () => `${snake(n)}(${cargs.map(c => c()).join(', ')})${info.throws ? '?' : ''}`, stmt: () => `let _ = ${snake(n)}(${cargs.map(c => c()).join(', ')})${info.throws ? '?' : ''};` };
  }
  // ---- T3: callbacks (closures) for the array methods map / filter / forEach / some / every / reduce / find / findIndex / sort
  const CB = new Set(['map', 'filter', 'forEach', 'some', 'every', 'reduce', 'find', 'findIndex', 'sort']);
  const isCb = (a, env) => a[0] === 'fn' || (a[0] === 'var' && !env.vars.has(a[1]) && !!defsRef[a[1]]);
  function makeClosure(fd, env, ptys) {
    if (fd.params.some(p => p.rest || p.def || p.pat[0] !== 'pvar')) NO('callback parameter pattern');
    if (fd.params.length > ptys.length) NO('callback with more parameters than the method passes');
    const info2 = { name: '$closure', closure: true, throws: false, ret: new TV(), retVoid: false, usedNames: new Map(), hoistList: [] };
    const env2 = { vars: new Map(env.vars), loops: [], info: info2, scopes: [{ declared: new Set() }], loopDepth: 0, hoisted: new Set(), pendingLabels: null, idMap: env.idMap };
    const pvs = fd.params.map((p, i) => newVar(env2, p.pat[1], ptys[i], {}));
    hoistVars(fd.body, env2);
    let lines;
    if (fd.exprBody) { const r = walkE(fd.body, env2); unify(info2.ret, r.t); lines = () => [unp(r.c())]; }
    else {
      const st = walkBlock(fd.body, env2);
      if (info2.retKinds && info2.retKinds.size > 1) NO('mixed return/void');
      if (!alwaysEnds(fd.body)) { if (info2.retSeen) NO('callback can fall off the end (undefined result)'); info2.retVoid = true; }
      if (info2.retVoid) unify(info2.ret, 'void');
      lines = st;
    }
    return {
      nparams: fd.params.length, ret: info2.ret, emit: () => {
        const ps = pvs.map(v => `${v.mut ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)}`);
        const hoist = info2.hoistList.map(v => `let ${v.mut || v.assigns > 1 || v.inLoopAssign ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)};`);
        return `|${ps.join(', ')}| -> ${rty(info2.ret)} {\n${[...hoist, ...lines()].join('\n')}\n}`;
      }
    };
  }
  function walkCallbackMethod(e, env, stmt) {
    const [, recv, name, args] = e; if (args.some(a => a[0] === 'spread')) NO('spread');
    const r = unwrapOpt(walkE(recv, env), name, env); const et = new TV(); unify(r.t, vec(et)); const rr = () => r.r ? r.r() : '&' + r.c();
    let cb = args[0];
    if (cb[0] === 'var') { const n = cb[1]; const ar = defsRef[n].params.length; if (defsRef[n].params.some(p => p.rest)) NO('rest parameter'); const ps = Array.from({ length: ar }, (_, i) => ({ pat: ['pvar', '$a' + i] })); cb = ['fn', { params: ps, body: ['call', ['var', n], ps.map((p, i) => ['var', '$a' + i])], exprBody: true }]; }
    const fd = cb[1];
    const loop = (fc, body, idxFrom) => {   // for-loop over the elements; the callback gets (value[, index])
      const useIdx = fc.nparams >= idxFrom + 1; return useIdx ? `for (i, x) in (${rr()}).iter().cloned().enumerate() { ${body('x', 'i as f64')} }` : `for x in (${rr()}).iter().cloned() { ${body('x', null)} }`;
    };
    const callArgs = (a, i) => i ? `${a}, ${i}` : a;
    if (name === 'reduce') {
      if (args.length !== 2) NO('reduce without an initial value');
      const init = walkE(args[1], env); const acc = new TV(); unify(acc, init.t);
      const fc = makeClosure(fd, env, [acc, et, 'num']); unify(fc.ret, acc);
      return { t: acc, c: () => `{ let mut f = ${fc.emit()}; let mut acc: ${rty(acc)} = ${unp(init.c())}; ${loop(fc, (x, i) => `acc = f(acc, ${callArgs(x, i)});`, 2)} acc }` };
    }
    if (args.length !== 1) NO('callback method with extra arguments');
    if (name === 'sort') {
      const fc = makeClosure(fd, env, [et, et]); unify(fc.ret, 'num'); const v = r.v; if (v) v.mut = true; const tgt = v ? v.id : 'tmp';
      const sorted = () => `${v ? '' : 'let mut tmp = ' + r.c() + '; '}{ let mut f = ${fc.emit()}; ${tgt}.sort_by(|a, b| { let r = f(a.clone(), b.clone()); if r < 0.0 { std::cmp::Ordering::Less } else if r > 0.0 { std::cmp::Ordering::Greater } else { std::cmp::Ordering::Equal } }); }`;
      if (!v) return { t: r.t, c: () => `{ ${sorted()} tmp }` };
      return { t: r.t, c: () => `{ ${sorted()} ${v.id}.clone() }`, stmt: () => sorted() };
    }
    const fc = makeClosure(fd, env, [et, 'num']);
    const truth = (call) => cond({ t: fc.ret, c: () => call })();
    if (name === 'map') return { t: vec(fc.ret), c: () => `{ let mut f = ${fc.emit()}; let mut out = Vec::new(); ${loop(fc, (x, i) => `out.push(f(${callArgs(x, i)}));`, 1)} out }` };
    if (name === 'forEach') { const blk = () => `{ let mut f = ${fc.emit()}; ${loop(fc, (x, i) => `${find(fc.ret) === 'void' ? '' : 'let _ = '}f(${callArgs(x, i)});`, 1)} }`; return { t: 'void', c: blk, stmt: blk }; }
    if (name === 'filter') return { t: vec(et), c: () => `{ let mut f = ${fc.emit()}; let mut out = Vec::new(); ${loop(fc, (x, i) => `if ${truth(`f(${callArgs(x + '.clone()', i)})`)} { out.push(${x}); }`, 1)} out }` };
    if (name === 'some') return { t: 'bool', c: () => `{ let mut f = ${fc.emit()}; let mut found = false; ${loop(fc, (x, i) => `if ${truth(`f(${callArgs(x, i)})`)} { found = true; break; }`, 1)} found }` };
    if (name === 'every') return { t: 'bool', c: () => `{ let mut f = ${fc.emit()}; let mut all = true; ${loop(fc, (x, i) => `if !(${truth(`f(${callArgs(x, i)})`)}) { all = false; break; }`, 1)} all }` };
    if (name === 'find') return { t: opt(et), c: () => `{ let mut f = ${fc.emit()}; let mut res = None; ${loop(fc, (x, i) => `if ${truth(`f(${callArgs(x + '.clone()', i)})`)} { res = Some(${x}); break; }`, 1)} res }` };
    if (name === 'findIndex') return { t: 'num', c: () => `{ let mut f = ${fc.emit()}; let mut res = -1.0; for (i, x) in (${rr()}).iter().cloned().enumerate() { if ${truth(`f(${fc.nparams >= 2 ? 'x, i as f64' : 'x'})`)} { res = i as f64; break; } } res }` };
    NO('callback method ' + name);
  }

  function walkMcall(e, env, stmt) {
    const [, recv, name, args] = e; if (e[4]) NO('optional call'); if (typeof name !== 'string') NO('computed method');
    if (recv[0] === 'var' && recv[1] === 'Math' && !env.vars.has('Math')) {
      const as = args.map(a => { if (a[0] === 'spread') NO('spread'); return asNum(walkE(a, env)); });
      const MATH_OK = { floor: 'floor', ceil: 'ceil', abs: 'abs', sqrt: 'sqrt', trunc: 'trunc' };
      const FD = { sin: 1, cos: 1, tan: 1, asin: 1, acos: 1, atan: 1, atan2: 2, pow: 2 };
      if (FD[name] && as.length === FD[name]) return { t: 'num', c: () => `js_${name}(${as.map(a => unp(a.c())).join(', ')})` };
      if (['sin', 'cos', 'tan', 'asin', 'acos', 'atan', 'atan2', 'exp', 'log', 'log2', 'log10', 'pow', 'cbrt', 'hypot', 'sinh', 'cosh', 'tanh', 'expm1', 'log1p', 'fround'].includes(name)) NO('Math.' + name + ' (libm / fdlibm last-bit risk)');
      if (MATH_OK[name] && as.length === 1) return { t: 'num', c: () => `${as[0].c()}.${MATH_OK[name]}()` };
      if (name === 'round' && as.length === 1) return { t: 'num', c: () => `js_round(${as[0].c()})` };
      if (name === 'sign' && as.length === 1) return { t: 'num', c: () => `js_sign(${as[0].c()})` };
      if (name === 'imul' && as.length === 2) return { t: 'num', c: () => `js_imul(${as[0].c()}, ${as[1].c()})` };
      if ((name === 'min' || name === 'max') && as.length >= 1) return { t: 'num', c: () => as.map(a => a.c()).reduce((x, y) => `js_${name}(${x}, ${y})`) };
      NO('Math.' + name + '/' + as.length);
    }
    if (recv[0] === 'var' && recv[1] === 'Number' && !env.vars.has('Number') && args.length === 1) {
      const a = asNum(walkE(args[0], env)); const m = { isInteger: 'js_is_int', isSafeInteger: 'js_is_safe_int', isFinite: null, isNaN: null }[name];
      if (name === 'isNaN') return { t: 'bool', c: () => `(${a.c()}).is_nan()` }; if (name === 'isFinite') return { t: 'bool', c: () => `(${a.c()}).is_finite()` }; if (m) return { t: 'bool', c: () => `${m}(${a.c()})` };
    }
    if (recv[0] === 'var' && recv[1] === 'String' && name === 'fromCharCode' && args.length === 1) { const a = asNum(walkE(args[0], env)); return { t: 'str', c: () => `s_from_code(${a.c()})` }; }
    if ((name === 'valueOf' || name === 'getTime') && args.length === 0) {
      const d = unwrapOpt(walkE(recv, env), name, env); const td = find(d.t);
      if (td instanceof TV) unify(td, 'date');
      if (find(d.t) === 'date') return { t: 'num', c: () => `${d.c()}.0` };
      NO('method ' + name + ' on ' + tstr(d.t));
    }
    if (CB.has(name) && args.length >= 1 && isCb(args[0], env)) return walkCallbackMethod(e, env, stmt);
    const r = unwrapOpt(walkE(recv, env), name, env); const as = args.map(a => { if (a[0] === 'spread') NO('spread'); return walkE(a, env); });
    const rt = find(r.t); const rr = () => r.r ? r.r() : '&' + r.c();
    const isStr = rt === 'str', isVec = !(rt instanceof TV) && rt.k === 'vec';
    if (rt instanceof TV) { // decide by the method
      if (['charCodeAt', 'charAt', 'substring', 'trim', 'trimEnd', 'trimStart', 'startsWith', 'endsWith', 'split', 'toLowerCase', 'toUpperCase'].includes(name)) unify(rt, 'str');
      else if (['push', 'pop', 'shift', 'join'].includes(name)) unify(rt, vec(new TV()));
      else NO('method ' + name + ' on an undetermined type');
    }
    const T = find(r.t);
    if (T === 'regex') {
      if (name === 'test' && as.length === 1 && r.flags !== undefined && !/[gy]/.test(r.flags)) { unify(as[0].t, 'str'); return { t: 'bool', c: () => `re_test(&${r.c()}, ${argRef(as[0], 'str')})` }; }
      NO('regex method ' + name + (r.flags === undefined ? ' (flags unknown)' : ' (stateful regex)'));
    }
    if (T === 'str' && as[0] && find(as[0].t) === 'regex') {
      const re = as[0]; if (re.flags === undefined) NO('regex flags unknown'); const g = re.flags.includes('g'); if (re.flags.includes('y')) NO('sticky regex');
      if (name === 'match' && as.length === 1) return g ? { t: opt(vec('str')), c: () => `re_match_g(&${re.c()}, ${rr()})` } : { t: opt(vec(opt('str'))), c: () => `re_match(&${re.c()}, ${rr()})` };
      if (name === 'replace' && as.length === 2) { if (find(as[1].t) !== 'str') NO('replace with a callback'); return { t: 'str', c: () => `re_replace(&${re.c()}, ${rr()}, ${argRef(as[1], 'str')})` }; }
      if (name === 'split' && as.length === 1) { if (/(^|[^\\])\((?!\?)/.test(re.src)) NO('split with a capture group'); return { t: vec('str'), c: () => `re_split(${rr()}, &${re.c()})` }; }
      NO('string method ' + name + ' with a regex');
    }
    if (T === 'str') {
      const num1 = () => asNum(as[0]);
      if (name === 'charCodeAt' && as.length === 1) { const i = num1(); return { t: 'num', c: () => `s_code_at(${rr()}, ${unp(i.c())})` }; }
      if (name === 'charAt' && as.length === 1) { const i = num1(); return { t: 'str', c: () => `s_char_at(${rr()}, ${unp(i.c())})` }; }
      if ((name === 'slice' || name === 'substring') && (as.length === 1 || as.length === 2)) { const xs = as.map(asNum); return { t: 'str', c: () => `s_${name}(${rr()}, ${unp(xs[0].c())}, ${xs[1] ? 'Some(' + unp(xs[1].c()) + ')' : 'None'})` }; }
      if (name === 'indexOf' && (as.length === 1 || as.length === 2)) { unify(as[0].t, 'str'); const fr = as[1] ? asNum(as[1]) : null; return { t: 'num', c: () => fr ? `s_index_of_from(${rr()}, ${argRef(as[0], 'str')}, ${fr.c()})` : `s_index_of(${rr()}, ${argRef(as[0], 'str')})` }; }
      if (name === 'includes' && as.length === 1) { unify(as[0].t, 'str'); return { t: 'bool', c: () => `(s_index_of(${rr()}, ${argRef(as[0], 'str')}) >= 0.0)` }; }
      if ((name === 'startsWith' || name === 'endsWith') && as.length === 1) { unify(as[0].t, 'str'); return { t: 'bool', c: () => `s_${name === 'startsWith' ? 'starts' : 'ends'}_with(${rr()}, ${argRef(as[0], 'str')})` }; }
      if (name === 'split' && as.length === 1 && as[0].lit !== undefined) { return { t: vec('str'), c: () => `s_split(${rr()}, ${argRef(as[0], 'str')})` }; }
      if ((name === 'trim' || name === 'trimEnd' || name === 'trimStart') && as.length === 0) return { t: 'str', c: () => `s_${name === 'trim' ? 'trim' : name === 'trimEnd' ? 'trim_end' : 'trim_start'}(${rr()})` };
      if ((name === 'toLowerCase' || name === 'toUpperCase') && as.length === 0) return { t: 'str', c: () => `s_to_${name === 'toLowerCase' ? 'lower' : 'upper'}(${rr()})` };
      if (name === 'repeat' && as.length === 1) { const n = asNum(as[0]); markThrows(env); return { t: 'str', c: () => `s_repeat(${rr()}, ${n.c()})?` }; }
      NO('string method ' + name);
    }
    if (T.k === 'vec') {
      if (name === 'push' && as.length === 1 && stmt) { if (!r.v) NO('push on a temporary'); unify(T.e, as[0].t); r.v.mut = true; return { t: 'void', c: () => `${r.v.id}.push(${as[0].c()})`, stmt: () => `${r.v.id}.push(${as[0].c()});` }; }
      if (name === 'join' && as.length <= 1 && !(find(T.e) instanceof TV) && find(T.e).k === 'opt' && find(find(T.e).e) === 'str') { const sep0 = as[0] || { t: 'str', c: () => 's_lit(",")', r: () => '&s_lit(",")' }; unify(sep0.t, 'str'); return { t: 'str', c: () => `s_join_opt(${rr()}, ${argRef(sep0, 'str')})` }; }
      if (name === 'join' && as.length <= 1) { unify(T.e, 'str'); const sep = as[0] || { t: 'str', c: () => 's_lit(",")', r: () => '&s_lit(",")' }; unify(sep.t, 'str'); return { t: 'str', c: () => `s_join(${rr()}, ${argRef(sep, 'str')})` }; }
      if (name === 'slice' && (as.length === 1 || as.length === 2)) { const xs = as.map(asNum); return { t: T, c: () => `v_slice(${rr()}, ${unp(xs[0].c())}, ${xs[1] ? 'Some(' + unp(xs[1].c()) + ')' : 'None'})` }; }
      if (name === 'shift' && as.length === 0 && stmt) { if (!r.v) NO('shift on a temporary'); r.v.mut = true; return { t: 'void', c: () => `if !${r.v.id}.is_empty() { ${r.v.id}.remove(0); }`, stmt: () => `if !${r.v.id}.is_empty() { ${r.v.id}.remove(0); }` }; }
      if (name === 'includes' && as.length === 1) { unify(T.e, as[0].t); const et = find(T.e); if (et === 'str' || et === 'num') return { t: 'bool', c: () => `(${rr()}).contains(&${as[0].c()})` }; NO('includes element type'); }
      if (name === 'indexOf' && as.length === 1) { unify(T.e, as[0].t); return { t: 'num', c: () => `(${rr()}).iter().position(|x| *x == ${as[0].c()}).map_or(-1.0, |i| i as f64)` }; }
    }
    NO('method ' + name);
  }
  // ---- public ------------------------------------------------------------------------------
  return {
    needThrows,
    print(rootName) {
      const root = ensureFn(rootName);
      const out = [];
      for (const n of order) out.push(emitFn(fnInfo.get(n)));
      for (const [n, ci] of constInfo) { if (ci.lit) out.push(`const C_${n.replace(/[^\w]/g, '_').toUpperCase()}: ${rty(ci.ty)} = ${ci.code()};`); else out.push(`fn c_${snake(n)}() -> ${rty(ci.ty)} { ${ci.code()} }`); }
      const decl = [...structs.values()].map(st => `#[derive(Debug, Clone, PartialEq, Default)]\npub struct ${st.name} {\n${st.fields.map(([n, t]) => `    pub ${fld(n)}: ${t},`).join('\n')}\n}`);
      return { code: decl.concat(out).join('\n\n'), root: snake(rootName), params: root.ptype.map(t => ({ ty: res(t), rust: pty(t) })), ret: res(root.ret), retRust: rty(root.ret), throws: root.throws, types: root.ptype.map(t => tstr(t)), retType: tstr(root.ret), seeded: root.seeded, structNames: new Map([...structs].map(([k,v])=>[k,v.name])), fieldName0: fld, fnNames: order.slice(), allTypes: order.map(n => ({ fn: n, params: fnInfo.get(n).ptype.map(tstr), ret: tstr(fnInfo.get(n).ret) })) };
    },
  };
  function emitFn(info) {
    const f = info.f;
    // parameter lines
    const sig = info.paramVars.map((v, i) => { const pt = info.ptype[i]; const nm = v.used || v.dests ? v.id : '_' + v.id; return `${v.dests ? v.id : (v.reassigned || v.mut ? 'mut ' : '') + nm}: ${pty(pt)}`; });
    const pre = [];
    info.paramVars.forEach((v, i) => {
      if (v.dests) return;
      const fp = f.params[i]; const T = res(v.t);
      let init = v.id;
      if (fp.def) { const dc = v.defThunk(); init = dc.includes("(") ? `${v.id}.unwrap_or_else(|| ${dc})` : `${v.id}.unwrap_or(${dc})`; }
      if (v.reassigned || v.mut) {
        if (T === 'str' || T.k === 'vec') pre.push(`let mut ${v.id}: ${rty(v.t)} = ${fp.def ? init : v.id + '.to_vec()'};`);
        else if (fp.def) pre.push(`let mut ${v.id}: ${rty(v.t)} = ${init};`);
        else if (T.k === 'rec') pre.push(`let mut ${v.id}: ${rty(v.t)} = ${v.id}.clone();`);
        if (!pre.length || pre[pre.length - 1].indexOf(`let mut ${v.id}`) < 0) { /* numbers: `mut` in the signature */ }
      } else if (fp.def) pre.push(`let ${v.id}: ${rty(v.t)} = ${init};`);
    });
    // param that is passed by reference and reassigned -> owned copy has same name, so the signature name must differ
    const sig2 = info.paramVars.map((v, i) => { const pt = info.ptype[i]; const T = res(pt); const owned = (v.reassigned || v.mut) && (T === 'str' || T.k === 'vec' || T.k === 'rec'); const hasDef = f.params[i].def; const nm = v.used || v.dests ? v.id : '_' + v.id; if (v.dests) return `${v.id}: ${pty(pt)}`; if (owned || hasDef) return `${v.id}${v.used ? '' : ''}: ${pty(pt)}`; return `${(v.reassigned || v.mut) ? 'mut ' : ''}${nm}: ${pty(pt)}`; });
    // refs for borrowed params
    info.paramVars.forEach((v) => { const T = res(v.t); if (!v.dests && !(v.reassigned || v.mut) && !f.params[v.idx].def && (T === 'str' || T.k === 'vec' || T.k === 'rec')) v.ref = true; });
    const dests = info.pre.map(t => t());
    const hoist = (info.hoistList || []).map(v => `let ${v.mut || v.assigns > 1 || v.inLoopAssign ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)};`);
    const rt = rty(info.ret); const rtype = info.throws ? `Result<${rt}, JsErr>` : rt;
    let body;
    if (f.exprBody) { const c = info.bodyE(); body = [info.throws ? `Ok(${c})` : c]; }
    else { body = info.stmts(); if (info.retVoid && info.throws) body.push('Ok(())'); }
    if (!f.exprBody) { const last = body[body.length - 1]; const m = /^return (.*);$/.exec(last || ''); if (m && body.length >= 1) body[body.length - 1] = m[1]; }
    { const all = body.join('\n'); body = all.replace(/'([lc]\d+): /g, (m, l) => new RegExp("(break|continue) '" + l + "(?![\\w])").test(all) ? m : '').split('\n'); }
    return `pub fn ${snake(info.name)}(${sig2.join(', ')}) -> ${rtype} {\n${[...pre, ...dests, ...hoist, ...body].map(l => '    ' + l).join('\n')}\n}`;
  }
}
