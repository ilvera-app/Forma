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
const vec = (e) => ({ k: 'vec', e }), opt = (e) => ({ k: 'opt', e }), nul = (e) => ({ k: 'nul', e }), dict = (e) => ({ k: 'dict', e }), uni = (alts) => ({ k: 'uni', alts }), tup = (es) => ({ k: 'tup', es }), dv = (e) => ({ k: 'dv', e }), rec = (f) => ({ k: 'rec', f });
function occurs(v, t) { t = find(t); if (t === v) return true; if (typeof t === 'string') return false; if (t.es) return t.es.some(x => occurs(v, x)); if (t.e) return occurs(v, t.e); if (t.f) return [...t.f.values()].some(x => occurs(v, x)); return false; }
function rebindDv(a0, dvT) { let t = a0, last = null; while (t instanceof TV) { last = t; t = t.k; } if (!last) return false; last.k = dvT; return true; }
function unify(a0, b0) {
  let a = find(a0), b = find(b0); if (a === b) return;
  if (typeof a === 'string' && typeof b === 'object' && b.k === 'dv' && find(b.e) === a && rebindDv(a0, b)) return;       // T4: a number variable that also receives a looked-up property value becomes DictValue<num>
  if (typeof b === 'string' && typeof a === 'object' && a.k === 'dv' && find(a.e) === b) { if (rebindDv(b0, a)) return; return; }
  if (a instanceof TV) { if (occurs(a, b)) NO('recursive type'); a.k = b; return; }
  if (b instanceof TV) { if (occurs(b, a)) NO('recursive type'); b.k = a; return; }
  if (typeof a === 'string' || typeof b === 'string') NO('type clash ' + tstr(a) + ' vs ' + tstr(b));
  if (a.k !== b.k) NO('type clash ' + tstr(a) + ' vs ' + tstr(b));
  if (a.k === 'tup') { if (a.es.length !== b.es.length) NO('type clash ' + tstr(a) + ' vs ' + tstr(b)); a.es.forEach((x, i) => unify(x, b.es[i])); return; }
  if (a.k === 'uni') { if (a.alts.join('|') !== b.alts.join('|')) NO('type clash ' + tstr(a) + ' vs ' + tstr(b)); return; }
  if (a.k === 'vec' || a.k === 'opt' || a.k === 'nul' || a.k === 'dict' || a.k === 'dv') { if (a.pres || b.pres) a.pres = b.pres = true; unify(a.e, b.e); return; }
  if (a.k === 'rec') { const A0 = a.f.always, B0 = b.f.always; const al = A0 === undefined ? B0 : B0 === undefined ? A0 : new Set([...A0].filter(x => B0.has(x))); for (const [n, t] of b.f) { if (a.f.has(n)) unify(a.f.get(n), t); else a.f.set(n, t); } a.f.always = al; b.f = a.f; return; }
  NO('unify');
}
export function tstr(t) { t = find(t); if (t instanceof TV) return '?'; if (typeof t === 'string') return t; if (t.k === 'vec') return 'Vec<' + tstr(t.e) + '>'; if (t.k === 'opt') return (t.pres ? 'OptIn<' : 'Option<') + tstr(t.e) + '>'; if (t.k === 'nul') return 'Nul<' + tstr(t.e) + '>'; if (t.k === 'tup') return 'Tup<' + t.es.map(tstr).join(',') + '>'; if (t.k === 'uni') return 'Uni<' + t.alts.join('|') + '>'; if (t.k === 'dict') return 'Dict<' + tstr(t.e) + '>'; if (t.k === 'dv') return 'DictValue<' + tstr(t.e) + '>'; return '{' + [...t.f].map(([n, x]) => n + ':' + tstr(x)).join(',') + '}'; }
function resolved(t) { t = find(t); if (t instanceof TV) return false; if (typeof t === 'string') return true; if (t.k === 'uni') return true; if (t.k === 'tup') return t.es.every(resolved); if (t.e) return resolved(t.e); return [...t.f.values()].every(resolved); }
const isCopy = (t) => { t = find(t); if (t.k === 'tup') return t.es.every(isCopy); return t === 'num' || t === 'bool' || t === 'date' || ((t.k === 'opt' || t.k === 'nul') && isCopy(t.e)); };
const res = (t) => { if (!resolved(t)) NO('type not determined'); return find(t); };

// seed (observed/inferred type term) -> internal type; null when not representable
export function fromTerm(term) {
  if (term === 'num' || term === 'bool' || term === 'str') return term;
  if (term === '?') return new TV();
  if (term === 'other:Date') return 'date';
  if (term === 'undef' || term === 'null' || term === 'nil') return opt(new TV());
  if (typeof term === 'string') return null;
  if (term.tup) { const es = term.tup.map(fromTerm); return es.every(x => x) ? tup(es) : null; }
  if (term.vec) { const e = fromTerm(term.vec); return e && vec(e); }
  if (term.opt) { const e = fromTerm(term.opt); return e && opt(e); }
  if (term.rec) { const f = new Map(); for (const [k, v] of Object.entries(term.rec)) { const t = fromTerm(v); if (!t) return null; f.set(k, t); } return rec(f); }
  return null;
}
// ---- naming ---------------------------------------------------------------------------------
const KW = new Set('as break const continue crate else enum extern false fn for if impl in let loop match mod move mut pub ref return self Self static struct super trait true type unsafe use where while async await dyn abstract become box do final macro override priv typeof unsized virtual yield try s main'.split(' '));
const snake = (n) => { let r = n.replace(/[^\w]/g, '_').replace(/([a-z0-9])([A-Z])/g, '$1_$2').toLowerCase(); if (/^\d/.test(r)) r = '_' + r; return KW.has(r) ? r + '_' : r; };
const PROTO_KEYS = new Set(['constructor', '__defineGetter__', '__defineSetter__', 'hasOwnProperty', '__lookupGetter__', '__lookupSetter__', 'isPrototypeOf', 'propertyIsEnumerable', 'toString', 'valueOf', '__proto__', 'toLocaleString']);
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
  function markThrows(env) { if (env.tryDepth) return; if (!env.info) NO('throw in a constant'); if (env.info.closure) { if (!env.info.allowThrow) NO('throw inside a callback'); env.info.throws = true; return; } if (!env.info.throws) { env.info.throws = true; needThrows.add(env.info.name); } }
  function unwrapOpt(r, prop, env) { const t = find(r.t); if (t instanceof TV || t === 'num' || t === 'str' || t === 'bool' || t.k !== 'opt') return r; markThrows(env); const o = { t: t.e, c: () => `req(${r.c()}, ${JSON.stringify(prop)})?` }; return o; }
  function ensureFn(name, preTypes) {
    if (fnInfo.has(name)) return fnInfo.get(name);
    const f = defs[name]; if (!f) NO('call of unknown function ' + name);
    const info = { name, f, params: f.params.map(() => new TV()), ptype: null, ret: new TV(), retVoid: false, throws: mayThrow(name.replace(/Spec\d$/, '')), body: null, usedNames: new Map(), seeded: false };
    if (preTypes) preTypes.forEach((t, i) => { if (t && i < info.params.length) unify(info.params[i], t); });   // PR3 B7: a specialised copy starts from the call's argument types
    fnInfo.set(name, info); order.push(name);
    walkFn(f, info);
    return info;
  }
  function ensureConst(name) {
    if (constInfo.has(name)) return constInfo.get(name);
    let e = consts[name]; if (!e && !(opts.values && name in opts.values)) NO('module value ' + name + ' not a printable constant');
    if (e && e[0] === 'obj' && e[1].length === 0 && opts.values && name in opts.values) { const ov = opts.values[name]; if (ov && typeof ov === 'object' && !Array.isArray(ov) && Object.getPrototypeOf(ov) === Object.prototype && Object.keys(ov).length > 0) { const vv = valueConst(name, ov, new Unprint('module value ' + name + ' is filled at start-up')); constInfo.set(name, vv); return vv; } }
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
    if (v && typeof v === 'object' && !Array.isArray(v) && !ArrayBuffer.isView(v) && Object.getPrototypeOf(v) === Object.prototype) {     // T4: plain object built at start-up, used as a read-only dictionary (own keys only; Object.prototype keys handled in the lookup)
      const ks = Object.keys(v); if (!ks.length || ks.length > 4096 || ks.includes('__proto__')) throw err; const vk = (x) => typeof x === 'number' ? 'num' : typeof x === 'string' ? 'str' : typeof x === 'boolean' ? 'bool' : null; const kind = vk(v[ks[0]]); if (!kind || !ks.every(k => vk(v[k]) === kind) || Object.getOwnPropertyNames(v).length !== ks.length) throw err;
      const slit = (t) => /^[ -~]*$/.test(t) && !t.includes('"') && !t.includes(String.fromCharCode(92)) ? `s_lit(${JSON.stringify(t)})` : `vec![${[...Array(t.length).keys()].map(i => t.charCodeAt(i) + 'u16').join(', ')}]`;
      return { name, ty: dict(kind), code: () => 'vec![' + ks.map(k => `(${slit(k)}, ${lit(v[k])})`).join(', ') + ']', lit: false };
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
    finalizeRet(info, !alwaysEnds(f.body));
  }
  function collectAssigned(body) { const s = new Set(); const v = (x) => { if (!Array.isArray(x)) return; if (x[0] === 'assign' && x[2][0] === 'var') s.add(x[2][1]); if (x[0] === 'update' && x[3][0] === 'var') s.add(x[3][1]); if (x[0] === 'fn') return; for (const y of x) v(y); }; v(body); return s; }
  function hoistVars(body, env) {
    const names = []; const v = (x, top) => { if (!Array.isArray(x)) return; if (x[0] === 'fn' || x[0] === 'fndecl') return; if (x[0] === 'var' && x[1][0] === 'pvar') { names.push(x[1][1]); } for (const y of x) v(y); };
    // only hoist vars declared inside nested blocks / loops (top-level vars are handled in order)
    const nested = (ss, depth) => { for (const s of ss) { if (!Array.isArray(s)) continue; if (s[0] === 'var' && s[1][0] === 'pvar' && depth > 0) names.push(s[1][1]); else if (s[0] === 'multi') { for (const d of s[1]) if (d[0] === 'var' && d[1][0] === 'pvar' && depth > 0) names.push(d[1][1]); } else if (s[0] === 'block') nested(s[1], depth + 1); else if (s[0] === 'if') { nested([s[2]], depth + 1); if (s[3]) nested([s[3]], depth + 1); } else if (['while', 'dowhile'].includes(s[0])) nested([s[0] === 'while' ? s[2] : s[1]], depth + 1); else if (s[0] === 'for') { if (s[1] && s[1][0] === 'var') names.push(s[1][1][1]); nested([s[4]], depth + 1); } else if (s[0] === 'forof' || s[0] === 'forin') { if (s[1] === 'var' && s[2][0] === 'pvar') names.push(s[2][1]); nested([s[4]], depth + 1); } else if (s[0] === 'label') nested([s[2]], depth); else if (s[0] === 'try') { nested(s[1], depth + 1); if (s[3]) nested(s[3], depth + 1); if (s[4]) nested(s[4], depth + 1); } else if (s[0] === 'switch') for (const c of s[2]) nested(c[1], depth + 1); } };
    nested(body, 0);
    for (const n of new Set(names)) { if (env.vars.has(n)) continue; const v = newVar(env, n, new TV(), { deferred: true, hoisted: true }); env.hoisted.add(n); env.info.hoistList = env.info.hoistList || []; env.info.hoistList.push(v); }
  }
  function alwaysEnds(ss) { const l = ss[ss.length - 1]; if (!l) return false; if (l[0] === 'return' || l[0] === 'throw') return true; if (l[0] === 'if') return !!l[3] && alwaysEnds([l[2]]) && alwaysEnds([l[3]]); if (l[0] === 'block') return alwaysEnds(l[1]); if (l[0] === 'try') return !l[4] && !!l[3] && alwaysEnds(l[1]) && alwaysEnds(l[3]); if (l[0] === 'while' && l[1][0] === 'bool' && l[1][1] === true) return !JSON.stringify(l[2]).includes('"break"'); if (l[0] === 'for' && !l[2]) return !JSON.stringify(l[4]).includes('"break"'); return false; }
  // ---- helpers for rust type text ----------------------------------------------------------
  const structs = new Map();   // key -> {name, fields}
  function structOf(t) {
    const key = [...t.f].map(([n, x]) => n + ':' + rty(x)).sort().join(',');
    if (!structs.has(key)) { const name = 'Rec' + (structs.size + 1); structs.set(key, { name, fields: [...t.f].map(([n, x]) => [n, rty(x)]), always: new Set(t.f.always || []) }); }
    return structs.get(key);
  }
  const uniName = (t) => 'U' + t.alts.map(a => a[0].toUpperCase() + a.slice(1)).join('');
  const unisUsed = new Map(); const tupAlias = new Map();
  const pr3Helpers = new Map();   // PR3 B6: small helpers printed into the file when used (text in PR3_HELPERS)
  function rty(t) { t = res(t); if (t.k === 'tup') { const txt = '(' + t.es.map(rty).join(', ') + (t.es.length === 1 ? ',' : '') + ')'; if (!tupAlias.has(txt)) tupAlias.set(txt, 'Tup' + (tupAlias.size + 1)); return tupAlias.get(txt); } if (t.k === 'uni') { unisUsed.set(uniName(t), t.alts); return uniName(t); } if (t.k === 'dict') return 'Vec<(S, ' + rty(t.e) + ')>'; if (t.k === 'dv') return 'Option<' + rty(t.e) + '>'; if ((t.k === 'vec' || t.k === 'opt' || t.k === 'nul') && find(t.e).k === 'dv') NO('looked-up property value stored in a container'); if (t.k === 'rec' && [...t.f.values()].some(x => find(x).k === 'dv')) NO('looked-up property value stored in a record'); if (t === 'num') return 'f64'; if (t === 'bool') return 'bool'; if (t === 'str') return 'S'; if (t === 'date') return 'JsDate'; if (t === 'regex') return 'Re'; if (t === 'void') return '()'; if (t.k === 'vec') return 'Vec<' + rty(t.e) + '>'; if (t.k === 'opt' || t.k === 'nul') return 'Option<' + rty(t.e) + '>'; return structOf(t).name; }
  function pty(t) { t = res(t); if (t === 'str') return '&[u16]'; if (t.k === 'vec') return '&[' + rty(t.e) + ']'; if (t.k === 'rec') return '&' + rty(t); return rty(t); }  // parameter (borrowed) type
  const fieldIds = new Map(), fieldTaken = new Map();   // T4: field names are made injective (R and r would both become r)
  const fld = (n) => { if (fieldIds.has(n)) return fieldIds.get(n); let id = snake(n); if (fieldTaken.has(id) && fieldTaken.get(id) !== n) { let k = 2; while (fieldTaken.has(id + '_c' + k)) k++; id = id + '_c' + k; } fieldTaken.set(id, n); fieldIds.set(n, id); return id; };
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
  // PR5 A10: a nested function declaration used before its place in the block (JS hoists function declarations) is moved to just
  // before the first statement that names it, when no declaration lies between that statement and the function (so every variable
  // the function can see at that point is the same) and the function is not named earlier in a way that runs before it (only calls).
  function hoistFnDecls(ss) {
    const out = ss.slice(); const mentions = (x, n) => JSON.stringify(x).includes(JSON.stringify(['var', n]));
    for (let j = 0; j < out.length; j++) { const d = out[j]; if (!d || d[0] !== 'fndecl') continue; const n = d[1];
      const i = out.findIndex((x, k) => k < j && mentions(x, n)); if (i < 0) continue;
      if (out.slice(i, j).some(x => x && ['var', 'let', 'const', 'fndecl', 'multi'].includes(x[0]) && x !== out[i])) continue;
      if (out[i] && ['var', 'let', 'const'].includes(out[i][0]) && out[i][1][0] === 'pvar' && mentions(d, out[i][1][1])) continue;   // the function reads the variable being declared
      out.splice(j, 1); out.splice(i, 0, d); }
    return out;
  }
  function walkBlock(ss, env) { const ts = []; for (const s of flatMulti(mergeDecls(hoistFnDecls(ss)))) ts.push(walkGuard(s, env) || walkS(s, env)); return () => ts.flatMap(t => t()); }
  // T4: guard narrowing. `if (!v) <leave>` / `if (v === undefined) <leave>` on an optional local: the rest of the block sees the value itself.
  // printed as  let v = match v { Some(x) => x, None => { <leave> } };
  // T4: narrowing in if/else and in ?: on an optional local:  v === undefined ? A : B   ->   match v { None => A, Some(v) => B }
  function optTest(c, env) {
    if (!(c[0] === 'bin' && ['seq', 'sne', 'leq', 'lne'].includes(c[1]))) return null;
    { const g = typeofOptTest(c, env); if (g) return g; }
    let x = c[2], l = c[3]; if (l[0] !== 'undef' && !(l[0] === 'var' && l[1] === 'undefined')) { [x, l] = [l, x]; } if (!(l[0] === 'undef' || (l[0] === 'var' && l[1] === 'undefined' && !env.vars.has('undefined')))) return null;
    if (x[0] !== 'var') return null; const v = env.vars.get(x[1]); if (!v || v.fc) return null; if (find(v.t) instanceof TV) unify(v.t, opt(new TV())); const t = find(v.t); if (t instanceof TV || typeof t === 'string' || t.k !== 'opt') return null;
    return { v, name: x[1], t, noneFirst: c[1] === 'seq' || c[1] === 'leq' };
  }
  // PR5 A4: `typeof v === "<name of T>"` / `typeof v === "undefined"` on an optional local v: Option<T> (T = number, string or boolean) is
  // T or undefined, so the test is v.is_some() / v.is_none() and the matching branch sees the value itself (same printing as v === undefined).
  function typeofOptTest(c, env) {
    let a = c[2], b = c[3]; if (b[0] === 'un' && b[1] === 'typeof') [a, b] = [b, a];
    if (!(a[0] === 'un' && a[1] === 'typeof' && a[2][0] === 'var' && b[0] === 'str')) return null;
    const v = env.vars.get(a[2][1]); if (!v || v.fc) return null; const t = find(v.t); if (t instanceof TV || typeof t === 'string' || t.k !== 'opt') return null;
    const it = find(t.e); if (!isPrim(it)) return null; const eq = c[1] === 'seq' || c[1] === 'leq';
    if (b[1] === typeofName(it)) return { v, name: a[2][1], t, noneFirst: !eq };
    if (b[1] === 'undefined') return { v, name: a[2][1], t, noneFirst: eq };
    return null;
  }
  function withNarrowed(env, g, fn) { const old = g.v; const nv = newVar(env, g.name, g.t.e, {}); nv.id = old.id; old.used = true; let out; try { out = fn(nv); } finally { env.vars.set(g.name, old); } return { nv, out }; }
  const leaves = (s) => { if (!s) return false; if (s[0] === 'return' || s[0] === 'throw' || s[0] === 'break' || s[0] === 'continue') return true; if (s[0] === 'block') return s[1].length > 0 && leaves(s[1][s[1].length - 1]); return false; };
  function walkGuard(s, env) {
    if (s[0] !== 'if' || s[3] || !leaves(s[2])) return null;
    const c = s[1]; let name = null, objOnly = false, nullTest = false;
    if (c[0] === 'un' && c[1] === 'not' && c[2][0] === 'var') { name = c[2][1]; objOnly = true; }
    else if (c[0] === 'bin' && ['seq', 'leq'].includes(c[1]) && c[2][0] === 'var' && (c[3][0] === 'undef' || (c[3][0] === 'var' && c[3][1] === 'undefined'))) name = c[2][1];
    else if (c[0] === 'bin' && ['seq', 'leq'].includes(c[1]) && c[2][0] === 'var' && c[3][0] === 'null') { name = c[2][1]; nullTest = true; }
    if (!name) return null;
    const v = env.vars.get(name); if (!v || v.fc) return null; const t = find(v.t); if (t instanceof TV || t === 'num' || t === 'str' || t === 'bool' || t === 'date' || t === 'void' || t === 'regex' || (t.k !== 'opt' && t.k !== 'nul')) return null;
    if (nullTest && t.k !== 'nul') return null; if (!nullTest && !objOnly && t.k !== 'opt') return null;
    const it = find(t.e); if (it instanceof TV) return null;
    if (objOnly && isPrim(it) && t.k === 'opt' && !JSON.stringify(s[2]).includes(JSON.stringify(['var', name]))) {
      // PR5 A14: `if (!v) <leave>` on Option<number|text|bool> (the leave part not naming v): absent is mapped to the falsy value of T
      // (0 / "" / false), which keeps the test's outcome (undefined is falsy too); the rest of the block sees that plain value, which is the
      // present value (the test left otherwise).  let v: T = v.unwrap_or(<falsy>); if !<truthy v> { <leave> }
      const b0 = walkS(s[2], env); v.used = true; const old0 = v;
      const nv0 = declare(env, name, t.e, {}); nv0.id = old0.id; nv0.param = false;
      const fz = it === 'num' ? '0.0_f64' : it === 'str' ? 'Vec::new()' : 'false';
      return () => [`let ${nv0.mut ? 'mut ' : ''}${nv0.id}: ${rty(nv0.t)} = ${old0.id}.unwrap_or(${fz});`, `if !(${truthyOf(it, nv0.id)}) {`, ...b0(), '}'];
    }
    if (objOnly && !(it !== 'num' && it !== 'str' && it !== 'bool')) return null;
    const b = walkS(s[2], env); v.used = true; const sc = env.scopes[env.scopes.length - 1]; sc.prev = sc.prev || new Map(); const old = v;
    const nv = declare(env, name, t.e, {}); nv.id = old.id; nv.param = false;
    return () => [`let ${nv.mut ? 'mut ' : ''}${nv.used ? '' : '_'}${nv.id}: ${rty(nv.t)} = match ${old.id} {`, 'Some(x) => x,', 'None => {', ...b(), '}', '};'];
  }
  const flatMulti = (ss) => ss.flatMap(s => s[0] === 'multi' ? s[1] : [s]);
  let lbl = 0;
  function declare(env, n, tv, o) { const sc = env.scopes[env.scopes.length - 1]; sc.prev = sc.prev || new Map(); sc.prev.set(n, env.vars.get(n)); sc.declared.add(n); return newVar(env, n, tv, o); }
  // T4: unions of primitive values (number | text | boolean) as Rust enums; made where branches / returns of different primitive types meet
  const isPrim = (t) => t === 'num' || t === 'str' || t === 'bool';
  function joinUni(items) { const ts = items.map(x => find(x.t)); if (ts.some(t => t instanceof TV)) return null; const alts = new Set(); for (const t of ts) { if (isPrim(t)) alts.add(t); else if (t.k === 'uni') t.alts.forEach(x => alts.add(x)); else return null; } if (alts.size < 2) return null; return uni([...alts].sort()); }
  function wrapU(r, U) { const t = find(r.t); const c = unp(r.c()); if (t.k === 'uni') { if (t.alts.join('|') !== U.alts.join('|')) NO('union widening'); return c; } return `${uniName(U)}::${t[0].toUpperCase() + t.slice(1)}(${c})`; }
  function dvWrap(vt, r, un = true) { const T = find(vt); const c = un ? unp(r.c()) : r.c(); return (!(T instanceof TV) && T.k === 'dv' && find(r.t) === 'num') ? `Some(${c})` : c; }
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
          // PR5 A15: `let x;` (starts undefined) that the function compares with undefined is Option<T>, starting None
          const body0 = env.info && env.info.f && !env.info.closure ? JSON.stringify(env.info.f.body) : ''; const vx = JSON.stringify(['var', n]);
          if (body0 && ['seq', 'sne', 'leq', 'lne'].some(op => body0.includes(JSON.stringify(['bin', op, ['var', n], ['undef']])) || body0.includes(JSON.stringify(['bin', op, ['var', n], ['var', 'undefined']])) || body0.includes(JSON.stringify(['bin', op, ['undef'], ['var', n]])))) {
            const v = declare(env, n, opt(new TV()), { optFromUndef: true }); v.mut = true; v.assigns++;
            return () => opts.noInit && (opts.noInit.has(v.id) || opts.noInit.has(snake(env.info.name) + ':' + v.id)) ? [`let mut ${v.id}: ${rty(v.t)};`] : [`let mut ${v.used ? '' : '_'}${v.id}: ${rty(v.t)} = None;`];   // A15 + A9: a None that is never read is not printed
          }
          const tv = new TV(); const v = declare(env, n, tv, { deferred: true });
          return () => v.movedIn && !v.used && !v.assigns && !resolved(v.t) ? [] : [`let ${v.mut || v.assigns > 1 || v.inLoopAssign ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)};`];
        }
        const r = walkE(s[2], env);
        if (hv) { unify(hv.t, r.t); hv.assigns++; if (env.loopDepth > 0) hv.inLoopAssign = true; return () => [`${hv.id} = ${unp(r.c())};`]; }
        const sc = env.scopes[env.scopes.length - 1];
        if (sc.declared.has(n)) { const v0 = env.vars.get(n); unify(v0.t, r.t); v0.assigns++; v0.mut = true; return () => [`${v0.id} = ${r.c()};`]; }
        const tv = new TV(); unify(tv, r.t); const v = declare(env, n, tv, { suffix: '' });
        return () => opts.noInit && (opts.noInit.has(v.id) || (env.info && opts.noInit.has(snake(env.info.name) + ':' + v.id))) ? [`let mut ${v.id}: ${rty(v.t)};`] : [`let ${v.mut ? 'mut ' : ''}${v.used || v.mut ? '' : '_'}${v.id}: ${rty(v.t)} = ${dvWrap(v.t, r)};`];
      }
      case 'expr': { const r = walkEffect(s[1], env); return () => r(); }
      case 'return': {
        info.retSeen = true; info.rets = info.rets || []; const inTry = !!env.tryDepth; if (inTry) env.tryHasReturn = true;
        const isU = !s[1] || s[1][0] === 'undef' || (s[1][0] === 'var' && s[1][1] === 'undefined' && !env.vars.has('undefined')), isN = !!s[1] && s[1][0] === 'null';
        const flatNow = !!env.tryFlat; const wrapIt = (inner) => { const w = info.retWrap ? `Some(${inner})` : inner; return inTry ? (flatNow ? `return Ok(${w});` : `return Ok(Some(${w}));`) : info.throws ? `return Ok(${w});` : `return ${w};`; };
        if (isU) { const rec0 = { kind: 'undef' }; info.rets.push(rec0); const flat0 = inTry && env.tryFlat; return () => { if (info.retVoid) return [inTry ? (flat0 ? 'return Ok(());' : 'return Ok(Some(()));') : info.throws ? 'return Ok(());' : 'return;']; return [inTry ? (flat0 ? 'return Ok(None);' : 'return Ok(Some(None));') : info.throws ? 'return Ok(None);' : 'return None;']; }; }
        if (isN) { info.rets.push({ kind: 'null' }); const flat1 = inTry && env.tryFlat; return () => [inTry ? (flat1 ? 'return Ok(None);' : 'return Ok(Some(None));') : info.throws ? 'return Ok(None);' : 'return None;']; }
        const r = walkE(s[1], env); info.rets.push({ kind: 'val', t: r.t, r }); return () => [wrapIt(info.retUni ? wrapU(r, info.retUni) : unp(r.c()))];
      }
      case 'throw': {
        const e = s[1]; if (!(e[0] === 'new' && e[1][0] === 'var' && /^(Error|TypeError|RangeError|SyntaxError)$/.test(e[1][1]))) NO('throw of a non-error value');
        if (info.closure && !env.tryDepth) { if (!info.allowThrow) NO('throw inside a callback'); info.throws = true; }
        const cls = e[1][1]; let msg = null; if (e[2].length === 1) { const m = walkE(e[2][0], env); msg = coerceStr(m); } else if (e[2].length === 0) msg = { c: () => 's_lit("")' }; else NO('throw args');
        return () => [`return Err(JsErr { class: ${JSON.stringify(cls)}, msg: ${msg.c()} });`];
      }
      case 'if': {
        { const g = optTest(s[1], env); if (g && (s[3] || !g.noneFirst)) {
          const ns = g.noneFirst ? s[2] : (s[3] || ['empty']), ss = g.noneFirst ? (s[3] || ['empty']) : s[2];
          const nb = walkS(ns, env); const { nv, out: sb } = withNarrowed(env, g, () => walkS(ss, env));
          const subj = () => isCopy(g.t) ? g.v.id : `${g.v.id}.clone()`;
          return () => [`match ${subj()} {`, 'None => {', ...nb(), '}', `Some(${nv.used ? nv.id : '_'}) => {`, ...sb(), '}', '}'];
        } }
        const fold = foldCond(s[1], env);
        if (fold !== null) { const b = walkS(fold ? s[2] : (s[3] || ['empty']), env); return () => ['{', ...b(), '}']; }
        const c = cond(walkE(s[1], env)); const a = walkS(s[2], env); const b = s[3] ? walkS(s[3], env) : null;
        return () => [`if ${unp(c())} {`, ...a(), b ? '} else {' : '', ...(b ? b() : []), '}'].filter(x => x !== '');
      }
      case 'block': { pushScope(env); const b = walkBlock(s[1], env); popScope(env); return () => ['{', ...b(), '}']; }
      case 'while': case 'dowhile': {
        const id0 = lbl++; const lp = { brk: `'l${id0}`, cont: `'c${id0}`, labels: env.pendingLabels || [], isWhile: s[0] === 'while' }; env.pendingLabels = null;
        env.loops.push(lp); env.loopDepth++;
        const ce = s[0] === 'while' ? walkE(s[1], env) : walkE(s[2], env); const c = cond(ce); const b = walkS(s[0] === 'while' ? s[2] : s[1], env);
        env.loops.pop(); env.loopDepth--;
        if (s[0] === 'while') return () => unp(c()) === 'true' ? [`${lp.brk}: loop {`, ...b(), '}'] : [`${lp.brk}: while ${unp(c())} {`, ...b(), '}'];
        return () => [`${lp.brk}: loop {`, `${lp.cont}: {`, ...b(), '}', ce.rel && find(ce.t) === 'bool' ? `if f_not_${ce.rel.op.slice(0, 2)}(${ce.rel.x.c()}, ${ce.rel.y.c()}) { break; }` : `if !(${c()}) { break; }`, '}'];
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
        return () => [`${lp.brk}: for ${v.mut ? 'mut ' : ''}${v.used ? '' : '_'}${v.id} in (${it.r ? it.r() : '&' + it.c()}).iter().cloned() {`, `${lp.cont}: {`, ...b(), '}', '}'];
      }
      case 'switch': {   // T4: switch with strict equality; groups of empty cases fall into the next body; every non-empty body must leave (break/return/throw/continue)
        const id0 = lbl++; const lp = { brk: `'l${id0}`, cont: null, labels: env.pendingLabels || [], isSwitch: true }; env.pendingLabels = null;
        const d = walkE(s[1], env); const sw = '$sw' + id0; pushScope(env); const dv = declare(env, sw, d.t, {}); dv.used = true;
        env.loops.push(lp);
        const groups = []; let pend = [];
        s[2].forEach((c, ci) => { pend.push(c[0]); if (c[1].length === 0 && ci < s[2].length - 1) return; const last = c[1][c[1].length - 1]; const ends = last && (last[0] === 'break' || last[0] === 'return' || last[0] === 'throw' || last[0] === 'continue'); if (!ends && ci < s[2].length - 1) NO('switch fallthrough'); let body = c[1]; if (last && last[0] === 'break' && last[1] === null) body = body.slice(0, -1); groups.push({ tests: pend, body }); pend = []; });
        const gs = groups.map(g => { const tests = g.tests.filter(t => t !== null).map(t => cond(walkE(['bin', 'seq', ['var', sw], t], env))); pushScope(env); const b = walkBlock(g.body, env); popScope(env); return { tests, isDef: g.tests.includes(null), b }; });
        env.loops.pop(); popScope(env);
        const defIdx = gs.findIndex(g => g.isDef); if (defIdx >= 0 && defIdx !== gs.length - 1 && gs[defIdx].tests.length) NO('switch default shared with cases');
        return () => { const ordered = defIdx >= 0 ? [...gs.filter(g => !g.isDef), gs[defIdx]] : gs; const out = []; ordered.forEach((g, i) => { const head = g.isDef ? '{' : `if ${g.tests.map(t => t()).join(' || ')} {`; out.push((i > 0 ? '} else ' : '') + (g.isDef ? (i > 0 ? '{' : '{') : head.replace(/^/, ''))); out.push(...g.b()); }); if (ordered.length) out.push('}'); return [`${lp.brk}: {`, `let ${dv.id}: ${rty(dv.t)} = ${unp(d.c())};`, ...out, '}']; };
      }
      case 'try': {   // T4: try/catch. The try body runs in a closure returning Result; ANY JsErr thrown inside it (throw statements, throwing calls, runtime errors) is caught.
        if (s[4]) NO('try with finally'); if (!s[3]) NO('try without catch'); if (info.closure) NO('try inside a callback'); if (env.tryDepth) NO('nested try'); if (s[2] && s[2][0] !== 'pvar') NO('catch pattern');
        const id0 = lbl++; env.tryDepth = 1; env.tryHasReturn = false; env.tryFlat = alwaysEnds(s[1]); pushScope(env); const b = walkBlock(s[1], env); popScope(env); env.tryDepth = 0; const hasRet = env.tryHasReturn; const flat = env.tryFlat && hasRet; env.tryHasReturn = false; env.tryFlat = false;
        pushScope(env); const cb = walkBlock(s[3], env); popScope(env);
        const hasBrk = JSON.stringify(s[1]).includes('"break"') || JSON.stringify(s[1]).includes('"continue"'); if (hasBrk) NO('break/continue inside try');
        return () => { const rt = info.retVoid ? '()' : rty(info.ret); const nm = 'try' + id0; const retTy = hasRet ? (flat ? `Result<${rt}, JsErr>` : `Result<Option<${rt}>, JsErr>`) : 'Result<(), JsErr>';
          const okArm = info.retVoid ? (info.throws ? 'return Ok(());' : 'return;') : (info.throws ? 'return Ok(v);' : 'return v;');
          if (hasRet && flat) return [`let mut ${nm} = || -> ${retTy} {`, ...b(), '};', info.retVoid ? `if ${nm}().is_ok() { ${okArm} }` : `if let Ok(v) = ${nm}() { ${okArm} }`, '{', ...cb(), '}'];
          if (!hasRet) return [`let mut ${nm} = || -> ${retTy} {`, ...b(), 'Ok(())', '};', `if ${nm}().is_err() {`, ...cb(), '}'];
          return [`let mut ${nm} = || -> ${retTy} {`, ...b(), 'Ok(None)', '};', `match ${nm}() {`, `Ok(Some(v)) => { ${okArm} }`, 'Ok(None) => {}', 'Err(_) => {', ...cb(), '}', '}']; };
      }
      case 'label': { env.pendingLabels = [...(env.pendingLabels || []), s[1]]; const inner = walkS(s[2], env); env.pendingLabels = null; return inner; }
      case 'break': case 'continue': {
        let lp; if (s[1] === null) lp = s[0] === 'continue' ? [...env.loops].reverse().find(l => !l.isSwitch) : env.loops[env.loops.length - 1]; else lp = [...env.loops].reverse().find(l => l.labels.includes(s[1]));
        if (!lp) NO('break/continue target');
        if (s[0] === 'continue') lp.usedCont = true; return () => [s[0] === 'break' ? `break ${lp.brk};` : (lp.isWhile ? `continue ${lp.brk};` : `break ${lp.cont};`)];
      }
    }
    NO('statement ' + s[0]);
  }
  // T4: the result type of a function: values, `return null` (Nul<T>), bare return / falling off the end / `return undefined` (Option<T>)
  function finalizeRet(info, fall) {
    for (const r of info.rets || []) if (r.kind === 'val' && !(find(r.t) instanceof TV) && find(r.t).k === 'dv') NO('looked-up property value returned');
    const taint = (t) => { t = find(t); if (t instanceof TV || typeof t === 'string') return false; if (t.matchArr) return true; if (t.e) return taint(t.e); if (t.es) return t.es.some(taint); if (t.f) return [...t.f.values()].some(taint); return false; };
    for (const r of info.rets || []) if (r.kind === 'val' && taint(r.t)) NO('result holds a regex match array (it also carries index, input and groups)');
    const rets = info.rets || []; const vals = rets.filter(r => r.kind === 'val'), nuls = rets.filter(r => r.kind === 'null'), und = rets.filter(r => r.kind === 'undef');
    const undef = und.length > 0 || fall; if (nuls.length && undef && vals.length) NO('both null and undefined results'); if (nuls.length && und.length) NO('both null and undefined results');
    if (!rets.length && !fall) return;
    if (!vals.length) { if (nuls.length) { unify(info.ret, nul(new TV())); info.retWrap = false; info.retNone = true; return; } unify(info.ret, 'void'); info.retVoid = true; return; }
    const T = new TV(); { const rts = vals.map(v => find(v.t)); if (vals.length > 1 && rts.every(t => !(t instanceof TV) && (isPrim(t) || t.k === 'uni')) && new Set(rts.map(t => tstr(t))).size > 1) { const U = joinUni(vals); if (U) { info.retUni = U; unify(T, U); } } }
    if (!info.retUni) for (const v of vals) unify(T, v.t); const tt = find(T);
    if (nuls.length || undef) { if (!(tt instanceof TV) && (tt.k === 'opt' || tt.k === 'nul')) NO('nested optional result'); unify(info.ret, nuls.length ? nul(T) : opt(T)); info.retWrap = true; info.retFall = fall; }
    else unify(info.ret, T);
  }
  function declareLocalFn(name, fd, env) {
    if (fd.params.some(p => p.rest || p.def || p.pat[0] !== 'pvar')) NO('nested function parameter pattern');
    const ptys = fd.params.map(() => new TV());
    const v = declare(env, name, new TV(), {}); v.t = 'void';
    // PR5 A11: an outer `var x;` (no value) that only this nested function uses, and that the function always sets (plain x = e, e not
    // naming x, as a top-level statement) before any other use of x, is a local of the function (no value is carried between calls
    // that could be seen: each call sets it first; nothing outside reads it).
    const own = [];
    if (env.info && env.info.f && !env.info.closure) { const whole = JSON.stringify(env.info.f.body), mine = JSON.stringify(fd.body);
      for (const [n0, ov] of env.vars) { if (!ov.deferred || ov.used || ov.assigns || ov.param || ov.fc || ov.hoisted) continue; const pat = JSON.stringify(['var', n0]);
        const cnt = (t) => t.split(pat).length - 1; if (cnt(mine) === 0 || cnt(mine) !== cnt(whole)) continue;
        const first = fd.body.find(st => JSON.stringify(st).includes(pat)); if (!first || first[0] !== 'expr' || first[1][0] !== 'assign' || first[1][1] !== '=' || first[1][2][0] !== 'var' || first[1][2][1] !== n0 || JSON.stringify(first[1][3]).includes(pat)) continue;
        own.push(n0); ov.movedIn = true; } }
    const fc = makeClosure(fd, env, ptys, { allowThrow: true, own }); fc.ptys = ptys; v.fc = fc;   // PR5 A10: a nested function may throw (it returns Result, calls use ?)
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
      if (a[0] === 'un' && a[1] === 'typeof' && b[0] === 'str') { const x = tryType(a[2], env); if (x === null) return null;
        if (typeof x === 'object' && x.k === 'opt' && isPrim(find(x.e))) { if (b[1] === typeofName(find(x.e)) || b[1] === 'undefined') return null; return (e[1] === 'seq' || e[1] === 'leq') ? false : true; }   // PR5 A4
        const n = typeofName(x); if (n === null) return null; const eq = n === b[1]; return (e[1] === 'seq' || e[1] === 'leq') ? eq : !eq; }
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
      if (t.k === 'vec' || t.k === 'rec' || t.k === 'tup') return `{ let _ = ${c}; true }`;
      if (t.k === 'opt' || t.k === 'nul') { const it = find(t.e); if (it === 'bool') return `(${c} == Some(true))`; if (it === 'num') return `${c}.is_some_and(truthy_num)`; if (it === 'str') return `${c}.is_some_and(|x| !x.is_empty())`; return `${c}.is_some()`; }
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
  function asNum(x, ctx) {
    const t = find(x.t); if (t instanceof TV) { unify(t, 'num'); return x; } if (t === 'num') return x;
    if (t.k === 'dv') { if (ctx === 'add') NO('+ on a looked-up property (a prototype key would give text)'); if (find(t.e) === 'num') return { t: 'num', c: () => `${x.c()}.unwrap_or(f64::NAN)` }; NO('number expected, found ' + tstr(t)); }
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
      case 'null': { return { t: nul(new TV()), c: () => 'None', nullLit: true }; }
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
        if (e[1] === 'not') { if (a.rel && find(a.t) === 'bool') { const { op, x, y } = a.rel; return { t: 'bool', c: () => `f_not_${op.slice(0, 2)}(${x.c()}, ${y.c()})` }; } const c = cond(a); return { t: 'bool', c: () => negate(c()) }; }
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
        { const g = optTest(e[1], env); if (g) {
          const nonE = g.noneFirst ? e[2] : e[3], someE = g.noneFirst ? e[3] : e[2];
          const nb = walkE(nonE, env); const { nv, out: sb } = withNarrowed(env, g, () => walkE(someE, env));
          const subj = () => isCopy(g.t) ? g.v.id : `${g.v.id}.clone()`;
          { const tn = find(nb.t), ts = find(sb.t); const optOf = (o, p) => !(o instanceof TV) && typeof o === 'object' && o.k === 'opt' && isPrim(find(o.e)) && find(o.e) === p;   // PR5 A4: T on one side, Option<T> on the other -> Option<T>
            if (optOf(ts, tn)) return { t: sb.t, c: () => `match ${subj()} { None => Some(${nb.c()}), Some(${nv.used ? nv.id : '_'}) => ${sb.c()} }` };
            if (optOf(tn, ts)) return { t: nb.t, c: () => `match ${subj()} { None => ${nb.c()}, Some(${nv.used ? nv.id : '_'}) => Some(${sb.c()}) }` }; }
          unify(nb.t, sb.t);
          return { t: nb.t, c: () => `match ${subj()} { None => ${nb.c()}, Some(${nv.used ? nv.id : '_'}) => ${sb.c()} }` };
        } }
        { const litN = (x) => x[0] === 'null' ? 'null' : (x[0] === 'undef' || (x[0] === 'var' && x[1] === 'undefined' && !env.vars.has('undefined'))) ? 'undef' : null; const la = litN(e[2]), lb = litN(e[3]);
          if ((la || lb) && !(la && lb)) { const c0 = cond(walkE(e[1], env)); const other = la ? walkE(e[3], env) : walkE(e[2], env); const L = la || lb; const to = find(other.t); if (!(to instanceof TV) && (to.k === 'opt' || to.k === 'nul')) NO('nested optional result of ?:'); const rt2 = L === 'null' ? nul(other.t) : opt(other.t);
            return { t: rt2, c: () => `if ${c0()} { ${la ? 'None' : `Some(${other.c()})`} } else { ${la ? `Some(${other.c()})` : 'None'} }` }; } }
        const c = cond(walkE(e[1], env)), a = walkE(e[2], env), b = walkE(e[3], env); { const ta = find(a.t), tb = find(b.t); if (!(ta instanceof TV) && !(tb instanceof TV) && ta !== tb && (isPrim(ta) || ta.k === 'uni') && (isPrim(tb) || tb.k === 'uni')) { const U = joinUni([a, b]); if (U) return { t: U, c: () => `if ${c()} { ${wrapU(a, U)} } else { ${wrapU(b, U)} }` }; } } unify(a.t, b.t); return { t: a.t, c: () => `if ${c()} { ${a.c()} } else { ${b.c()} }` };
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
        const raw = e[1].map(x => { if (x[0] === 'spread' || x[0] === 'hole') NO('array spread/hole'); return walkE(x, env); });
        { const ts = raw.map(r => find(r.t)); if (raw.length >= 2 && ts.every(t => !(t instanceof TV) && (isPrim(t))) && new Set(ts).size > 1) return { t: tup(raw.map(r => r.t)), c: () => `(${raw.map(i => unp(i.c())).join(', ')})` }; }   // T4: [number, text] is a tuple
        const et = new TV(); const items = raw.map(r => { unify(et, r.t); return r; });
        return { t: vec(et), c: () => `vec![${items.map(i => i.c()).join(', ')}]` };
      }
      case 'obj': {
        const f = new Map(); const items = [];
        for (const p of e[1]) { if (p[0] !== 'kv' || p[1][0] !== 'str' || p[3] === 'computed') NO('object member kind'); const r = walkE(p[2], env); f.set(p[1][1], r.t); items.push([p[1][1], r]); }
        f.always = new Set(items.map(([k]) => k)); const t = rec(f); return { t, c: () => { const rt = res(t); const st = structOf(rt); const missing = [...rt.f].filter(([k]) => !items.some(([k2]) => k2 === k)); if (missing.some(([, ft]) => find(ft).k !== 'opt')) NO('object literal lacks a required field'); return `${st.name} { ${items.map(([k, r]) => `${fld(k)}: ${r.c()}`).join(', ')}${missing.length ? (items.length ? ', ' : '') + '..Default::default()' : ''} }`; } };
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
    const a = walkE(o, env); { const ta0 = find(a.t); if (!(ta0 instanceof TV) && ta0.k === 'dict') { const kk = walkE(k, env); if (find(kk.t) instanceof TV) unify(kk.t, 'str'); if (find(kk.t) !== 'str') NO('dictionary key that is not text'); return { t: dv(ta0.e), c: () => `dict_get(&${a.c()}, ${argRef(kk, 'str')})` }; } }
    if (k[0] === 'num' && Number.isInteger(k[1]) && k[1] >= 0) { const a2 = unwrapOpt(a, String(k[1]), env); const t2 = find(a2.t); if (!(t2 instanceof TV) && t2.k === 'tup') { const ix = k[1]; if (ix >= t2.es.length) NO('tuple index out of range'); return { t: t2.es[ix], c: () => { const base = a2.v ? a2.v.id : `(${a2.c()})`; return isCopy(t2.es[ix]) ? `${base}.${ix}` : `${base}.${ix}.clone()`; } }; } }
    const i = asNum(walkE(k, env)); const t = find(a.t);
    if (t instanceof TV) NO('index on an undetermined type');
    if (t === 'str') return { t: opt('str'), c: () => `s_index(${a.r ? a.r() : '&' + a.c()}, ${unp(i.c())})` };
    if (t.k === 'vec') { const et = find(t.e); if (!(et instanceof TV) && et.k === 'opt') return { t: t.e, c: () => `v_index(${a.r ? a.r() : '&' + a.c()}, ${unp(i.c())}).flatten()` }; return { t: opt(t.e), c: () => `v_index(${a.r ? a.r() : '&' + a.c()}, ${unp(i.c())})` }; }
    NO('index of ' + tstr(t));
  }
  function walkBin(e, env) {
    const op = e[1];
    const f = foldCond(e, env); if (f !== null) return { t: 'bool', c: () => String(f) };
    if (op === 'in') {     // T4: `"k" in obj` on a record (a field that may be absent is Option<T>; a present field holding undefined is outside the domain) or on a read-only dictionary
      if (e[2][0] !== 'str') NO('in with a computed key'); const key = e[2][1]; if (PROTO_KEYS.has(key)) NO('in with an Object.prototype key');
      const o = walkE(e[3], env); const to = find(o.t);
      if (!(to instanceof TV) && to.k === 'dict') return { t: 'bool', c: () => `dict_has(&${o.c()}, &${s16lit(key)})` };
      if (!(to instanceof TV) && to.k !== 'rec') NO('in on ' + tstr(to));
      const fld0 = (!(to instanceof TV) && to.f.has(key)) ? find(to.f.get(key)) : null;
      if (fld0 && !(fld0 instanceof TV) && fld0.k !== 'opt') return { t: 'bool', c: () => 'true' };
      if (fld0 && !(fld0 instanceof TV)) fld0.pres = true;
      else { const ft = opt(new TV()); ft.pres = true; unify(o.t, rec(new Map([[key, ft]]))); }
      return { t: 'bool', c: () => { const base = o.v ? o.v.id : `(${o.c()})`; return `${base}.${fld(key)}.is_some()`; } };
    }
    const a = walkE(e[2], env), b = walkE(e[3], env);
    const NUMOPS = { sub: '-', mul: '*', div: '/', mod: '%' }; const BIT = { band: 'js_band', bor: 'js_bor', bxor: 'js_bxor', shl: 'js_shl', shr: 'js_shr', ushr: 'js_ushr' };
    if (NUMOPS[op]) { const x = asNum(a), y = asNum(b); return { t: 'num', c: () => `(${x.c()} ${NUMOPS[op]} ${y.c()})` }; }
    if (BIT[op]) { const x = asNum(a), y = asNum(b); return { t: 'num', c: () => `${BIT[op]}(${x.c()}, ${y.c()})` }; }
    if (op === 'add') {
      const ta = find(a.t), tb = find(b.t);
      if (ta === 'str' || tb === 'str' || (ta instanceof TV && tb instanceof TV && false)) { const x = coerceStr(a), y = coerceStr(b); return { t: 'str', c: () => `s_cat(${x.r()}, ${y.r()})` }; }
      if (ta instanceof TV && tb instanceof TV) { unify(ta, tb); return { t: a.t, c: () => res(a.t) === 'str' ? `s_cat(&${a.c()}, &${b.c()})` : res(a.t) === 'num' ? `(${a.c()} + ${b.c()})` : NO('+ on ' + tstr(a.t)) }; }
      const optNum = (x) => !(x instanceof TV) && x.k === 'opt' && find(x.e) === 'num';
      if ((optNum(ta) && (tb === 'num' || optNum(tb))) || (optNum(tb) && ta === 'num')) { const x = asNum(a, 'add'), y = asNum(b, 'add'); return { t: 'num', c: () => `(${x.c()} + ${y.c()})` }; }
      if (ta === 'num' || tb === 'num' || ta instanceof TV || tb instanceof TV) { const x = asNum(a, 'add'), y = asNum(b, 'add'); return { t: 'num', c: () => `(${x.c()} + ${y.c()})` }; }
      NO('+ on ' + tstr(ta));
    }
    if (['lt', 'le', 'gt', 'ge'].includes(op)) {
      const rel = { lt: '<', le: '<=', gt: '>', ge: '>=' }[op]; const ta = find(a.t), tb = find(b.t);
      if (ta === 'str' && tb === 'str') return { t: 'bool', c: () => `(${a.c()} ${rel} ${b.c()})` };
      if (ta instanceof TV && tb === 'str') { unify(ta, 'str'); return { t: 'bool', c: () => `(${a.c()} ${rel} ${b.c()})` }; }
      const x = asNum(a), y = asNum(b); return { t: 'bool', rel: { op, x, y }, c: () => `(${x.c()} ${rel} ${y.c()})` };
    }
    if (['seq', 'sne', 'leq', 'lne'].includes(op)) {
      const eq = op === 'seq' || op === 'leq'; const ta = find(a.t), tb = find(b.t);
      // comparisons with undefined / null
      const isNil = (x) => x.nilLit;
      const nlit = (x) => x[0] === 'null' ? 'null' : (x[0] === 'undef' || (x[0] === 'var' && x[1] === 'undefined' && !env.vars.has('undefined'))) ? 'undef' : null;
      const la = nlit(e[2]), lb = nlit(e[3]);
      if (la || lb) {      // T4: null and undefined are different values: Option<T> = T or undefined; Nul<T> = T or null
        const strict = op === 'seq' || op === 'sne';
        if (la && lb) { const same = strict ? la === lb : true; return { t: 'bool', c: () => String(eq ? same : !same) }; }
        const other = la ? b : a; const L = la || lb; const to = find(other.t);
        if (to instanceof TV) unify(to, L === 'null' ? nul(new TV()) : opt(new TV()));
        return { t: 'bool', c: () => { const t2 = res(other.t); const hit = strict ? (L === 'null' ? t2.k === 'nul' : t2.k === 'opt') : (t2.k === 'nul' || t2.k === 'opt'); return hit ? `${other.c()}.${eq ? 'is_none' : 'is_some'}()` : (eq ? 'false' : 'true'); } };
      }
      if ((!(ta instanceof TV) && ta.k === 'dv' && tb === 'num') || (!(tb instanceof TV) && tb.k === 'dv' && ta === 'num')) return { t: 'bool', c: () => ta === 'num' ? `(Some(${a.c()}) ${eq ? '==' : '!='} ${b.c()})` : `(${a.c()} ${eq ? '==' : '!='} Some(${b.c()}))` };
      if ((!(ta instanceof TV) && ta.k === 'dv') || (!(tb instanceof TV) && tb.k === 'dv')) NO('comparison of a looked-up property value');
      if (ta instanceof TV || tb instanceof TV) unify(a.t, b.t); else if (ta !== tb) { if (find(ta).k === 'opt' && find(ta).e === tb) { } else if (find(tb).k === 'opt' && find(tb).e === ta) { } else if (op === 'seq' || op === 'sne') { return { t: 'bool', c: () => eq ? 'false' : 'true' }; } else NO('loose equality across types'); }
      return { t: 'bool', c: () => { const T = res(a.t), U = res(b.t); if (T.k === 'vec' || T.k === 'rec' || T.k === 'tup') NO('identity comparison of objects'); if (T.k === 'opt' && U !== T && !(U.k === 'opt')) return `(${a.c()} ${eq ? '==' : '!='} Some(${b.c()}))`; if (U.k === 'opt' && !(T.k === 'opt')) return `(Some(${a.c()}) ${eq ? '==' : '!='} ${b.c()})`; return `(${a.c()} ${eq ? '==' : '!='} ${b.c()})`; } };
    }
    NO('binary ' + op + (op === 'pow' ? ' (V8 pow differs from libm in the last bit)' : ''));
  }
  function walkAssign(e, env, stmt) {
    const t = e[2]; const op = e[1];
    if (t[0] === 'get') {      // struct field
      if (t[2][0] !== 'str' || op !== '=') NO('assignment to a member'); const o = walkE(t[1], env); if (!o.v) NO('field assignment on a temporary'); o.v.mut = true;
      const r = walkE(e[3], env); const to0 = find(o.t); const exists = !(to0 instanceof TV) && to0.k === 'rec' && to0.f.has(t[2][1]);
      if (!exists && !(to0 instanceof TV) && to0.k === 'rec') { const rv = find(r.t); if (!(rv instanceof TV) && (rv.k === 'opt' || rv.k === 'nul')) NO('field added by assignment holds an optional value'); unify(o.t, rec(new Map([[t[2][1], opt(r.t)]]))); return { t: 'void', c: () => `${o.v.id}.${fld(t[2][1])} = Some(${r.c()})` }; }   // T4: a field added after the literal is Option (None = absent)
      const ft = new TV(); unify(o.t, rec(new Map([[t[2][1], ft]]))); unify(ft, r.t); return { t: 'void', c: () => `${o.v.id}.${fld(t[2][1])} = ${r.c()}` };
    }
    if (t[0] !== 'var') NO('assignment target ' + t[0]); const n = t[1]; const v = env.vars.get(n); if (!v) NO('assignment to outer variable ' + n);
    v.mut = true; v.assigns++; if (env.loopDepth > 0) v.inLoopAssign = true;
    if (v.param && !v.reassignedSet) { v.reassignedSet = true; v.reassigned = true; }
    const sym = { '+=': 'add', '-=': 'sub', '*=': 'mul', '/=': 'div', '%=': 'mod', '&=': 'band', '|=': 'bor', '^=': 'bxor', '<<=': 'shl', '>>=': 'shr', '>>>=': 'ushr' };
    if (op === '=') {
      const r = walkE(e[3], env);
      { const tv = find(v.t), tr = find(r.t); if (!(tv instanceof TV) && typeof tv === 'object' && tv.k === 'opt' && find(tv.e) instanceof TV && isPrim(tr) && v.optFromUndef) unify(tv.e, tr);
        if (!(tv instanceof TV) && typeof tv === 'object' && tv.k === 'opt' && isPrim(find(tv.e)) && tr === find(tv.e)) return { t: v.t, c: () => `${v.id} = Some(${unp(r.c())})`, stmt: () => `${v.id} = Some(${unp(r.c())});` }; }   // PR5 A7: a number/text/bool stored into an Option<T> variable is Some(value)
      // `x = x || {}` style defaulting of an optional value
      unify(v.t, r.t); return { t: v.t, c: () => `${v.id} = ${dvWrap(v.t, r, false)}`, stmt: () => `${v.id} = ${dvWrap(v.t, r, false)};` };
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
      if (lv.fc.throws) markThrows(env); const q = () => lv.fc.throws ? '?' : '';
      return { t: lv.fc.ret, c: () => `${lv.id}(${as.map(a => unp(a.c())).join(', ')})${q()}`, stmt: () => `let _ = ${lv.id}(${as.map(a => unp(a.c())).join(', ')})${q()};` };
    }
    const al = consts[n]; if (al && al[0] === 'get' && al[1][0] === 'var' && al[1][1] === 'Math' && al[2][0] === 'str') return walkMcall(['mcall', ['var', 'Math'], al[2][1], e[2], false], env, stmt);
    if (!defsRef[n]) {
      const as = e[2].map(a => { if (a[0] === 'spread') NO('spread argument'); return walkE(a, env); });
      if (n === 'isNaN' && as.length === 1) { const x = asNum(as[0]); return { t: 'bool', c: () => `(${x.c()}).is_nan()` }; }
      if ((n === 'decodeURIComponent' || n === 'encodeURIComponent') && as.length === 1) { const a0 = as[0]; if (find(a0.t) instanceof TV) unify(a0.t, 'str'); const a1 = find(a0.t) === 'str' ? a0 : coerceStr(a0); markThrows(env); return { t: 'str', c: () => `${n === 'decodeURIComponent' ? 'uri_decode_component' : 'uri_encode_component'}(${argRef(a1, 'str')})?` }; }
      if (n === 'String' && as.length === 1) return coerceStr(as[0]);
      if (n === 'Boolean' && as.length === 1) { const cb = cond(as[0]); return { t: 'bool', c: () => `(${cb()})` }; }   // PR3: Boolean(x) = truthiness of x (same rule as an if-condition)
      if (n === 'Number' && as.length === 1) { if (find(as[0].t) instanceof TV) unify(as[0].t, 'num'); const t = find(as[0].t); if (t === 'num') return as[0]; if (t === 'bool') return { t: 'num', c: () => `(${as[0].c()} as u8 as f64)` }; NO('Number() of ' + tstr(t)); }
      if (n === 'parseFloat' && as.length === 1) { if (find(as[0].t) instanceof TV) unify(as[0].t, 'str'); if (find(as[0].t) !== 'str') NO('parseFloat of ' + tstr(as[0].t)); pr3Helpers.set('pr3_parse_float', PR3_HELPERS.pr3_parse_float); return { t: 'num', c: () => `pr3_parse_float(${argRef(as[0], 'str')})` }; }   // PR3 B6
      if (n === 'parseInt' && (as.length === 1 || as.length === 2)) { unify(as[0].t, 'str'); const rx = as[1] ? asNum(as[1]) : null; return { t: 'num', c: () => `js_parse_int(${argRef(as[0], 'str')}, ${rx ? rx.c() : '0.0'})` }; }
      NO('call of unknown function ' + n);
    }
    // PR3 B7: call-site specialisation. When an argument's known type cannot be the callee's known parameter type (e.g. a Date
    // function called with a number), a second copy of the callee is printed for these argument types (name__2, __3).
    let info = ensureFn(n); let cn = n;
    { const as0 = e[2].map((a) => tryType(a, env)); const incompatible = (x, y) => { x = find(x); y = find(y); if (x === null || y === null || x === undefined || y === undefined || x instanceof TV || y instanceof TV) return false; if (typeof x === 'string' || typeof y === 'string') return x !== y && !(typeof x === 'string' && typeof y === 'object' && y.k === 'dv') && !(typeof y === 'string' && typeof x === 'object' && x.k === 'dv'); return x.k !== y.k; };
      if (as0.some((t, i) => i < info.ptype.length && t !== null && !info.f.params[i].def && incompatible(t, info.ptype[i]))) {
        let k = 2; while (k < 5) { const nm2 = n + 'Spec' + k; if (!defs[nm2]) { defs[nm2] = defs[n]; } const i2 = ensureFn(nm2, as0); if (!as0.some((t, i) => i < i2.ptype.length && t !== null && incompatible(t, i2.ptype[i]))) { info = i2; cn = nm2; break; } k++; }
        if (cn === n) NO('type clash at a call of ' + n + ' (no specialisation fits)');
      } }
    if (env.info.closure && info.throws && !env.tryDepth) { if (!env.info.allowThrow) NO('call of a throwing function inside a callback'); env.info.throws = true; }
    if (e[2].length > info.f.params.length) NO('more arguments than parameters');
    const as = e[2].map((a) => { if (a[0] === 'spread') NO('spread argument'); return walkE(a, env); });
    const cargs = [];
    for (let i = 0; i < info.f.params.length; i++) {
      const pt = info.ptype[i]; const a = as[i];
      if (!a) { if (info.f.params[i].def) { cargs.push(() => 'None'); continue; } unify(pt, opt(new TV())); cargs.push(() => 'None'); continue; }
      if (info.f.params[i].def) { const ta = find(a.t); if (!(ta instanceof TV) && ta.k === 'opt') unify(pt, a.t); else { unify(find(pt).e, a.t); cargs.push(() => `Some(${unp(argRef(a, find(pt).e))})`); continue; } }
      else { const tp = find(pt), ta = find(a.t); if (!(tp instanceof TV) && typeof tp === 'object' && tp.k === 'opt' && isPrim(find(tp.e)) && ta === find(tp.e)) { cargs.push(() => `Some(${unp(a.c())})`); continue; } unify(pt, a.t); }   // PR5 A7: a number/text/bool passed to an Option<T> parameter is Some(value)
      cargs.push(() => unp(argRef(a, pt)));
    }
    const rt = info.ret;
    return { t: rt, c: () => `${snake(cn)}(${cargs.map(c => c()).join(', ')})${info.throws ? '?' : ''}`, stmt: () => `let _ = ${snake(cn)}(${cargs.map(c => c()).join(', ')})${info.throws ? '?' : ''};` };
  }
  // ---- T3: callbacks (closures) for the array methods map / filter / forEach / some / every / reduce / find / findIndex / sort
  const CB = new Set(['map', 'filter', 'forEach', 'some', 'every', 'reduce', 'find', 'findIndex', 'sort']);
  const isCb = (a, env) => a[0] === 'fn' || (a[0] === 'var' && !env.vars.has(a[1]) && !!defsRef[a[1]]);
  function makeClosure(fd, env, ptys, copts = {}) {
    if (fd.params.some(p => p.rest || p.def || p.pat[0] !== 'pvar')) NO('callback parameter pattern');
    if (fd.params.length > ptys.length) NO('callback with more parameters than the method passes');
    const info2 = { name: '$closure', closure: true, allowThrow: !!copts.allowThrow, throws: false, ret: new TV(), retVoid: false, usedNames: new Map(), hoistList: [] };
    const env2 = { vars: new Map(env.vars), loops: [], info: info2, scopes: [{ declared: new Set() }], loopDepth: 0, hoisted: new Set(), pendingLabels: null, idMap: env.idMap };
    const pvs = fd.params.map((p, i) => newVar(env2, p.pat[1], ptys[i], {}));
    for (const n0 of copts.own || []) { const lv0 = newVar(env2, n0, new TV(), { deferred: true, hoisted: true }); lv0.id = env.vars.get(n0).id; info2.hoistList.push(lv0); }   // PR5 A11
    hoistVars(fd.body, env2);
    let lines;
    if (fd.exprBody) { const r = walkE(fd.body, env2); unify(info2.ret, r.t); lines = () => [info2.throws ? `Ok(${unp(r.c())})` : unp(r.c())]; }
    else {
      const st = walkBlock(fd.body, env2);
      finalizeRet(info2, !alwaysEnds(fd.body));
      lines = () => [...st(), ...(info2.retFall ? [info2.throws ? 'Ok(None)' : 'None'] : []), ...(info2.retVoid && info2.throws ? ['Ok(())'] : [])];
    }
    return {
      nparams: fd.params.length, ret: info2.ret, info2, get throws() { return info2.throws; }, emit: () => {
        const ps = pvs.map(v => `${v.mut ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)}`);
        const hoist = info2.hoistList.map(v => `let ${v.mut || v.assigns > 1 || v.inLoopAssign ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)};`);
        return `|${ps.join(', ')}| -> ${info2.throws ? 'Result<' + rty(info2.ret) + ', JsErr>' : rty(info2.ret)} {\n${[...hoist, ...lines()].join('\n')}\n}`;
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
    // PR5 A1: String.fromCharCode.apply(null, LIST) where LIST is an array literal (or c ? literal : literal) = the text of each code in order
    // (ES: fromCharCode(a, b) is the concatenation of fromCharCode(a) and fromCharCode(b); the items are evaluated left to right as before).
    if (name === 'apply' && recv[0] === 'get' && recv[1][0] === 'var' && recv[1][1] === 'String' && !env.vars.has('String') && recv[2][0] === 'str' && recv[2][1] === 'fromCharCode' && !recv[3] && args.length === 2 && (args[0][0] === 'null' || args[0][0] === 'undef')) {
      const rw = (x) => { if (x[0] === 'cond') return ['cond', x[1], rw(x[2]), rw(x[3])]; if (x[0] !== 'arr' || x[1].length === 0 || x[1].some(y => y[0] === 'spread' || y[0] === 'hole')) NO('fromCharCode.apply of a non-literal list'); return x[1].map(y => ['mcall', ['var', 'String'], 'fromCharCode', [y], false]).reduce((p, q) => ['bin', 'add', p, q]); };
      return walkE(rw(args[1]), env);
    }
    if ((name === 'valueOf' || name === 'getTime') && args.length === 0) {
      const d = unwrapOpt(walkE(recv, env), name, env); const td = find(d.t);
      if (td instanceof TV) unify(td, 'date');
      if (find(d.t) === 'date') return { t: 'num', c: () => `${d.c()}.0` };
      if (find(d.t) === 'num' && name === 'valueOf') return d;   // PR3 B7: Number.prototype.valueOf of a number is the number
      NO('method ' + name + ' on ' + tstr(d.t));
    }
    // PR5 A17: [i1, i2, ...].filter(Boolean).join(sep) with every item a text, an optional text, or `x && "lit"`: the items are evaluated in
    // order; filter(Boolean) keeps the truthy ones (here: non-empty texts; `x && "lit"` is "lit" when x is truthy, else the falsy x); join glues them.
    if (name === 'join' && args.length <= 1 && recv[0] === 'mcall' && recv[2] === 'filter' && !recv[4] && recv[1][0] === 'arr' && recv[3].length === 1 && recv[3][0][0] === 'var' && recv[3][0][1] === 'Boolean' && !env.vars.has('Boolean') && !defsRef.Boolean) {
      const sep = args[0] ? walkE(args[0], env) : { t: 'str', c: () => 's_lit(",")', r: () => '&s_lit(",")' }; unify(sep.t, 'str');
      const pushes = recv[1][1].map((it) => {
        if (it[0] === 'spread' || it[0] === 'hole') NO('filter(Boolean) list item kind');
        const condOf = (x) => { if (x[0] === 'or' || x[0] === 'and') { const p = condOf(x[1]), q = condOf(x[2]); return () => `(${unp(p())} ${x[0] === 'or' ? '||' : '&&'} ${unp(q())})`; } return cond(walkE(x, env)); };   // truthy(a || b) = truthy(a) || truthy(b); same for &&
        if (it[0] === 'and' && it[2][0] === 'str') { const c0 = condOf(it[1]); const lit = it[2][1]; return () => lit === '' ? `let _ = ${c0()};` : `if ${unp(c0())} { out.push(s_lit(${JSON.stringify(lit)})); }`; }
        const r0 = walkE(it, env); const t0 = find(r0.t);
        if (t0 === 'str') return () => `{ let x: S = ${unp(r0.c())}; if !x.is_empty() { out.push(x); } }`;
        if (!(t0 instanceof TV) && typeof t0 === 'object' && t0.k === 'opt' && find(t0.e) === 'str') return () => `if let Some(x) = ${unp(r0.c())} { if !x.is_empty() { out.push(x); } }`;
        NO('filter(Boolean) list item of type ' + tstr(t0));
      });
      return { t: 'str', c: () => `{ let mut out: Vec<S> = Vec::new(); ${pushes.map(f => f()).join(' ')} s_join(&out, ${argRef(sep, 'str')}) }` };
    }
    if (CB.has(name) && args.length >= 1 && isCb(args[0], env)) return walkCallbackMethod(e, env, stmt);
    if (name === 'replace' && args.length === 2 && isCb(args[1], env)) {     // T4: str.replace(regex, callback)
      const r0 = unwrapOpt(walkE(recv, env), name, env); unify(r0.t, 'str'); const re = walkE(args[0], env); if (find(re.t) !== 'regex') NO('replace with a callback and a non-regex pattern'); if (re.flags === undefined) NO('regex flags unknown'); if (re.flags.includes('y')) NO('sticky regex');
      let cb = args[1]; if (cb[0] === 'var') { const n = cb[1]; if (defsRef[n].params.length > 1) NO('replace callback with more parameters'); const ps = defsRef[n].params.map((_, i) => ({ pat: ['pvar', '$a' + i] })); cb = ['fn', { params: ps, body: ['call', ['var', n], ps.map((p, i) => ['var', '$a' + i])], exprBody: true }]; }
      const fd = cb[1]; if (fd.params.length > 1) NO('replace callback uses more than the matched text');
      const fc = makeClosure(fd, env, ['str'], { allowThrow: true }); unify(fc.ret, 'str'); if (fc.throws) markThrows(env);
      return { t: 'str', c: () => `re_replace_${fc.throws ? 'fn' : 'with'}(&${re.c()}, ${r0.r ? r0.r() : '&' + r0.c()}, &mut ${fc.emit()})${fc.throws ? '?' : ''}` };
    }
    const r = unwrapOpt(walkE(recv, env), name, env); const as = args.map(a => { if (a[0] === 'spread') NO('spread'); return walkE(a, env); });
    const rt = find(r.t); const rr = () => r.r ? r.r() : '&' + r.c();
    const isStr = rt === 'str', isVec = !(rt instanceof TV) && rt.k === 'vec';
    if (rt instanceof TV) { // decide by the method
      if (['charCodeAt', 'codePointAt', 'charAt', 'substring', 'trim', 'trimEnd', 'trimStart', 'startsWith', 'endsWith', 'split', 'toLowerCase', 'toUpperCase'].includes(name)) unify(rt, 'str');
      else if (['push', 'pop', 'shift', 'join'].includes(name)) unify(rt, vec(new TV()));
      else NO('method ' + name + ' on an undetermined type');
    }
    const T = find(r.t);
    if (T === 'num' && name === 'toString' && as.length === 1 && args[0][0] === 'num' && Number.isInteger(args[0][1]) && args[0][1] >= 2 && args[0][1] <= 36 && args[0][1] !== 10) {   // PR3 B8: Number.prototype.toString(radix)
      pr3Helpers.set('pr3_num_to_str_radix', PR3_HELPERS.pr3_num_to_str_radix); return { t: 'str', c: () => `pr3_num_to_str_radix(${unp(r.c())}, ${args[0][1]})` };
    }
    if (T === 'num' && name === 'toString' && as.length === 0) return { t: 'str', c: () => `js_num_to_str(${unp(r.c())})` };   // PR5 A13: Number.prototype.toString() = ToString(x)
    if (T === 'num' && name === 'toFixed' && as.length <= 1) { const d = as[0] ? asNum(as[0]) : num('0.0_f64'); markThrows(env); pr3Helpers.set('pr5_to_fixed', PR3_HELPERS.pr5_to_fixed); return { t: 'str', c: () => `pr5_to_fixed(${unp(r.c())}, ${unp(d.c())})?` }; }   // PR5 A13
    if (T === 'regex') {
      if (name === 'test' && as.length === 1 && r.flags !== undefined && !/[gy]/.test(r.flags)) { unify(as[0].t, 'str'); return { t: 'bool', c: () => `re_test(&${r.c()}, ${argRef(as[0], 'str')})` }; }
      NO('regex method ' + name + (r.flags === undefined ? ' (flags unknown)' : ' (stateful regex)'));
    }
    if (T === 'str' && as[0] && find(as[0].t) === 'regex') {
      const re = as[0]; if (re.flags === undefined) NO('regex flags unknown'); const g = re.flags.includes('g'); if (re.flags.includes('y')) NO('sticky regex');
      if (name === 'match' && as.length === 1) { if (g) return { t: opt(vec('str')), c: () => `re_match_g(&${re.c()}, ${rr()})` }; const mt = vec(opt('str')); mt.matchArr = true; return { t: opt(mt), c: () => `re_match(&${re.c()}, ${rr()})` }; }   // T4: a non-global match result is an array that also carries index / input / groups: it must not leave the function
      if (name === 'replaceAll' && as.length === 2 && g && find(as[1].t) === 'str') return { t: 'str', c: () => `re_replace(&${re.c()}, ${rr()}, ${argRef(as[1], 'str')})` };   // PR3: replaceAll with a /g regex is the same as replace with it (ES spec: replaceAll throws only for a non-global regex)
      if (name === 'replace' && as.length === 2) { if (find(as[1].t) !== 'str') NO('replace with a callback'); return { t: 'str', c: () => `re_replace(&${re.c()}, ${rr()}, ${argRef(as[1], 'str')})` }; }
      if (name === 'split' && as.length === 1) { if (/(^|[^\\])\((?!\?)/.test(re.src)) NO('split with a capture group'); return { t: vec('str'), c: () => `re_split(${rr()}, &${re.c()})` }; }
      NO('string method ' + name + ' with a regex');
    }
    if (T === 'str') {
      const num1 = () => asNum(as[0]);
      if (name === 'codePointAt' && as.length === 1) { const i = num1(); pr3Helpers.set('pr5_code_point_at', PR3_HELPERS.pr5_code_point_at); return { t: opt('num'), c: () => `pr5_code_point_at(${rr()}, ${unp(i.c())})` }; }   // PR5 A5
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
      if (name === 'replace' && as.length === 2 && typeof as[0].lit === 'string' && typeof as[1].lit === 'string' && !as[1].lit.includes('$')) { pr3Helpers.set('pr3_replace_lit', PR3_HELPERS.pr3_replace_lit); return { t: 'str', c: () => `pr3_replace_lit(${rr()}, ${argRef(as[0], 'str')}, ${argRef(as[1], 'str')})` }; }   // PR3 B6: first occurrence, no $ patterns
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
      for (const [, txt] of pr3Helpers) out.push(txt);
      for (const [n, ci] of constInfo) { if (ci.lit) out.push(`const C_${n.replace(/[^\w]/g, '_').toUpperCase()}: ${rty(ci.ty)} = ${ci.code()};`); else out.push(`fn c_${snake(n)}() -> ${rty(ci.ty)} { ${ci.code()} }`); }
      const unDecl = [...unisUsed].map(([n, alts]) => `#[derive(Debug, Clone, PartialEq)]\npub enum ${n} {\n${alts.map(a => `    ${a[0].toUpperCase() + a.slice(1)}(${a === 'num' ? 'f64' : a === 'str' ? 'S' : 'bool'}),`).join('\n')}\n}`);
      const tupDecl = [...tupAlias].map(([txt, nm]) => `type ${nm} = ${txt};`);
      const decl = tupDecl.concat(unDecl).concat([...structs.values()].map(st => `#[derive(Debug, Clone, PartialEq, Default)]\npub struct ${st.name} {\n${st.fields.map(([n, t]) => `    pub ${fld(n)}: ${t},`).join('\n')}\n}`));
      return { code: decl.concat(out).join('\n\n'), root: snake(rootName), params: root.ptype.map(t => ({ ty: res(t), rust: pty(t) })), ret: res(root.ret), retRust: rty(root.ret), throws: root.throws, types: root.ptype.map(t => tstr(t)), retType: tstr(root.ret), seeded: root.seeded, structNames: new Map([...structs].map(([k,v])=>[k,v.name])), tupAlias, structAlways: new Map([...structs.values()].map(v => [v.name, v.always])), fieldName0: fld, fnNames: order.slice(), allTypes: order.map(n => ({ fn: n, params: fnInfo.get(n).ptype.map(tstr), ret: tstr(fnInfo.get(n).ret) })) };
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
    const hoist = (info.hoistList || []).filter(v => resolved(v.t) || v.used || v.assigns > 0 || v.mut).map(v => `let ${v.mut || v.assigns > 1 || v.inLoopAssign ? 'mut ' : ''}${v.used ? '' : '_'}${v.id}: ${rty(v.t)};`);
    const rt = rty(info.ret); const rtype = info.throws ? `Result<${rt}, JsErr>` : rt;
    let body;
    if (f.exprBody) { const c = info.bodyE(); body = [info.throws ? `Ok(${c})` : c]; }
    else { body = info.stmts(); if (info.retVoid && info.throws) body.push('Ok(())'); if (info.retFall) body.push(info.throws ? 'Ok(None)' : 'None'); }
    if (!f.exprBody) { const last = body[body.length - 1]; const m = /^return (.*);$/.exec(last || ''); if (m && body.length >= 1) body[body.length - 1] = m[1]; }
    { const all = body.join('\n'); body = all.replace(/'([lc]\d+): /g, (m, l) => new RegExp("(break|continue) '" + l + "(?![\\w])").test(all) ? m : '').split('\n'); }
    return `pub fn ${snake(info.name)}(${sig2.join(', ')}) -> ${rtype} {\n${[...pre, ...dests, ...hoist, ...body].map(l => '    ' + l).join('\n')}\n}`;
  }
}

// PR3 B6: helper texts (each checked against node exhaustive-bounded, see pr3/TRUST_ADD.md; the prover models them by name)
export const PR3_HELPERS = {
  // port of V8 13.6 DoubleToRadixCString (src/numbers/conversions.cc), plus the NaN / Infinity / 0 cases of Number.prototype.toString
  pr3_num_to_str_radix: `pub fn pr3_num_to_str_radix(value: f64, radix: u32) -> S {
    if value.is_nan() {
        return "NaN".encode_utf16().collect();
    }
    if value.is_infinite() {
        return if value < 0.0 { "-Infinity" } else { "Infinity" }.encode_utf16().collect();
    }
    if value == 0.0 {
        return vec![48];
    }
    let chars: Vec<u16> = "0123456789abcdefghijklmnopqrstuvwxyz".encode_utf16().collect();
    let rd = radix as f64;
    let negative = value < 0.0;
    let mut value = value;
    if negative {
        value = -value;
    }
    let mut integer = value.floor();
    let mut fraction = value - integer;
    let next = f64::from_bits(value.to_bits() + 1);
    let mut delta = 0.5 * (next - value);
    let tiny = f64::from_bits(1);
    if tiny > delta {
        delta = tiny;
    }
    let mut frac_digits: Vec<u16> = vec![];
    if fraction >= delta {
        loop {
            fraction *= rd;
            delta *= rd;
            let digit = fraction as u32;
            frac_digits.push(chars[digit as usize]);
            fraction -= digit as f64;
            if (fraction > 0.5 || (fraction == 0.5 && (digit & 1) == 1)) && fraction + delta > 1.0 {
                loop {
                    match frac_digits.pop() {
                        None => {
                            integer += 1.0;
                            break;
                        }
                        Some(c) => {
                            let d = if c > 57 { (c - 97 + 10) as u32 } else { (c - 48) as u32 };
                            if d + 1 < radix {
                                frac_digits.push(chars[(d + 1) as usize]);
                                break;
                            }
                        }
                    }
                }
                break;
            }
            if fraction < delta {
                break;
            }
        }
    }
    let mut int_digits: Vec<u16> = vec![];
    while ((integer / rd).to_bits() >> 52 & 0x7ff) as i64 - 1075 > 0 {
        integer /= rd;
        int_digits.push(48);
    }
    loop {
        let remainder = integer % rd;
        int_digits.push(chars[remainder as usize]);
        integer = (integer - remainder) / rd;
        if integer <= 0.0 {
            break;
        }
    }
    let mut out: Vec<u16> = vec![];
    if negative {
        out.push(45);
    }
    out.extend(int_digits.iter().rev());
    if !frac_digits.is_empty() {
        out.push(46);
        out.extend(frac_digits.iter());
    }
    out
}`,
  pr3_replace_lit: `pub fn pr3_replace_lit(s: &[u16], pat: &[u16], rep: &[u16]) -> S {
    let i = s_index_of(s, pat);
    if i < 0.0 {
        return s.to_vec();
    }
    let k = i as usize;
    let mut o = s[..k].to_vec();
    o.extend_from_slice(rep);
    o.extend_from_slice(&s[k + pat.len()..]);
    o
}`,
  pr3_parse_float: `pub fn pr3_parse_float(s: &[u16]) -> f64 {
    let mut i = 0;
    while i < s.len() && is_ws(s[i]) {
        i += 1;
    }
    let mut neg = false;
    if i < s.len() && (s[i] == 43 || s[i] == 45) {
        neg = s[i] == 45;
        i += 1;
    }
    let inf: Vec<u16> = "Infinity".encode_utf16().collect();
    if s.len() >= i + 8 && s[i..i + 8] == inf[..] {
        return if neg { f64::NEG_INFINITY } else { f64::INFINITY };
    }
    let dig = |c: u16| (48..=57).contains(&c);
    let st = i;
    while i < s.len() && dig(s[i]) {
        i += 1;
    }
    let int_part = &s[st..i];
    let mut frac: &[u16] = &[];
    if i < s.len() && s[i] == 46 {
        let f0 = i + 1;
        let mut j = f0;
        while j < s.len() && dig(s[j]) {
            j += 1;
        }
        if !int_part.is_empty() || j > f0 {
            frac = &s[f0..j];
            i = j;
        }
    }
    if int_part.is_empty() && frac.is_empty() {
        return f64::NAN;
    }
    let mut exp: &[u16] = &[];
    let mut eneg = false;
    if i < s.len() && (s[i] == 101 || s[i] == 69) {
        let mut j = i + 1;
        let mut en = false;
        if j < s.len() && (s[j] == 43 || s[j] == 45) {
            en = s[j] == 45;
            j += 1;
        }
        let e0 = j;
        while j < s.len() && dig(s[j]) {
            j += 1;
        }
        if j > e0 {
            exp = &s[e0..j];
            eneg = en;
        }
    }
    let txt = |u: &[u16]| -> String { u.iter().map(|&c| c as u8 as char).collect() };
    let mut t = String::new();
    let ip = if int_part.is_empty() { "0".to_string() } else { txt(int_part) };
    let fp = if frac.is_empty() { "0".to_string() } else { txt(frac) };
    t.push_str(&ip);
    t.push('.');
    t.push_str(&fp);
    if !exp.is_empty() {
        t.push('e');
        if eneg {
            t.push('-');
        }
        t.push_str(&txt(exp));
    }
    let v: f64 = t.parse().unwrap_or(f64::NAN);
    if neg { -v } else { v }
}`,
  // PR5 A5: String.prototype.codePointAt(pos) (ES2023 22.1.3.4): undefined outside the text, else the code point at pos (a lead
  // surrogate followed by a trail surrogate gives the pair's code point; any other unit is its own value)
  pr5_code_point_at: `pub fn pr5_code_point_at(s: &[u16], pos: f64) -> Option<f64> {
    let p = if pos.is_nan() { 0.0 } else { pos.trunc() };
    if p < 0.0 || p >= s.len() as f64 {
        return None;
    }
    let i = p as usize;
    let first = s[i] as u32;
    if !(0xD800..=0xDBFF).contains(&first) || i + 1 == s.len() {
        return Some(first as f64);
    }
    let second = s[i + 1] as u32;
    if !(0xDC00..=0xDFFF).contains(&second) {
        return Some(first as f64);
    }
    Some(((first - 0xD800) * 0x400 + (second - 0xDC00) + 0x10000) as f64)
}`,
  // PR5 A13: Number.prototype.toFixed(fd) (ES2023 21.1.3.3), exact: n = nearest integer to x*10^f (the larger on a tie) with big integers;
  // checked vs node on 300,000 cases (pr5/tools/rechk/gen_c.mjs + to_fixed.rs)
  pr5_to_fixed: `pub fn pr5_to_fixed(x: f64, fd: f64) -> Result<S, JsErr> {
    let f = if fd.is_nan() { 0.0 } else { fd.trunc() };
    if !(0.0..=100.0).contains(&f) {
        return Err(JsErr {
            class: "RangeError",
            msg: s_lit("toFixed() digits argument must be between 0 and 100"),
        });
    }
    if !x.is_finite() {
        return Ok(js_num_to_str(x));
    }
    let f = f as usize;
    let neg = x < 0.0;
    let a = x.abs();
    if a >= 1e21 {
        let mut r = js_num_to_str(a);
        if neg {
            r.insert(0, 45);
        }
        return Ok(r);
    }
    let bits = a.to_bits();
    let be = ((bits >> 52) & 0x7ff) as i64;
    let frac = bits & ((1u64 << 52) - 1);
    let (m, e) = if be == 0 {
        (frac, -1074i64)
    } else {
        (frac | (1u64 << 52), be - 1075)
    };
    // n = the integer nearest to m * 2^e * 10^f, the larger one on a tie (exact, little-endian u32 limbs)
    let mut big: Vec<u32> = vec![m as u32, (m >> 32) as u32];
    for _ in 0..f {
        let mut carry: u64 = 0;
        for d in big.iter_mut() {
            let v = (*d as u64) * 10 + carry;
            *d = v as u32;
            carry = v >> 32;
        }
        if carry > 0 {
            big.push(carry as u32);
        }
    }
    if e >= 0 {
        let sh = e as usize;
        let mut out = vec![0u32; sh / 32];
        let mut carry: u32 = 0;
        for &d in big.iter() {
            if sh.is_multiple_of(32) {
                out.push(d);
            } else {
                out.push((d << (sh % 32)) | carry);
                carry = d >> (32 - sh % 32);
            }
        }
        if carry > 0 {
            out.push(carry);
        }
        big = out;
    } else {
        let k = (-e) as usize;
        let hb = k - 1;
        let half = hb / 32 < big.len() && (big[hb / 32] >> (hb % 32)) & 1 == 1;
        let mut out = Vec::new();
        for i in (k / 32)..big.len() {
            let lo = big[i] as u64;
            let hi = if i + 1 < big.len() {
                big[i + 1] as u64
            } else {
                0
            };
            out.push((((hi << 32) | lo) >> (k % 32)) as u32);
        }
        big = out;
        if half {
            let mut carry = 1u64;
            for d in big.iter_mut() {
                let v = *d as u64 + carry;
                *d = v as u32;
                carry = v >> 32;
                if carry == 0 {
                    break;
                }
            }
            if carry > 0 {
                big.push(carry as u32);
            }
        }
    }
    // decimal digits of n
    let mut digits: Vec<u16> = Vec::new();
    while big.iter().any(|&d| d != 0) {
        let mut rem: u64 = 0;
        for d in big.iter_mut().rev() {
            let v = (rem << 32) | (*d as u64);
            *d = (v / 10) as u32;
            rem = v % 10;
        }
        digits.push(48 + rem as u16);
    }
    if digits.is_empty() {
        digits.push(48);
    }
    digits.reverse();
    let mut m = digits;
    if f != 0 {
        if m.len() <= f {
            let mut z = vec![48u16; f + 1 - m.len()];
            z.extend_from_slice(&m);
            m = z;
        }
        let k = m.len();
        let mut r = m[..k - f].to_vec();
        r.push(46);
        r.extend_from_slice(&m[k - f..]);
        m = r;
    }
    if neg {
        m.insert(0, 45);
    }
    Ok(m)
}`,
};
