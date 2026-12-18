// RS1 whole-module / whole-project moves: inline tiny helpers, remove unused helpers, merge duplicate helpers across modules.
import { size, countVar, countAssign, pureSyn } from './stmts.mjs';
export const mstats = {};
const bump = (k, n = 1) => { mstats[k] = (mstats[k] || 0) + n; };
const LITT = new Set(['num', 'str', 'bool', 'null', 'undef']);
const GLOBALS = new Set(['Math', 'JSON', 'Object', 'Array', 'String', 'Number', 'Boolean', 'Date', 'RegExp', 'Error', 'TypeError', 'RangeError', 'SyntaxError', 'ReferenceError', 'Map', 'Set', 'parseInt', 'parseFloat', 'isNaN', 'isFinite', 'Infinity', 'NaN', 'undefined', 'BigInt', 'Number', 'encodeURIComponent', 'decodeURIComponent', 'escape', 'unescape']);
const patNames = (p, out) => { if (!Array.isArray(p)) return; if (p[0] === 'pvar') out.add(p[1]); else if (p[0] === 'pobj') { for (const q of p[1]) patNames(q[1], out); if (p[2]) out.add(p[2]); } else if (p[0] === 'parr') { for (const q of p[1]) patNames(q, out); if (p[2]) patNames(p[2], out); } else if (p[0] === 'pdef') patNames(p[1], out); };
// all names bound anywhere inside t (params, declarations, catch params, nested function names)
export function boundNames(t) {
  const out = new Set();
  const w = (x) => {
    if (Array.isArray(x)) {
      const g = x[0];
      if (g === 'let' || g === 'const' || g === 'var') patNames(x[1], out);
      if (g === 'multi') for (const d of x[1]) { patNames(d[1], out); }
      if (g === 'fndecl') out.add(x[1]);
      if (g === 'forof' || g === 'forin') patNames(x[2], out);
      if (g === 'try' && x[2]) patNames(x[2], out);
      for (const y of x) if (y && typeof y === 'object') w(y);
    } else if (x && typeof x === 'object' && x.params) { for (const p of x.params) { patNames(p.pat, out); if (p.def) w(p.def); } if (x.name) out.add(x.name); w(x.body); }
  };
  w(t); return out;
}
export function freeVars(fn) {
  const bound = boundNames(fn); const free = new Set();
  const w = (x) => { if (Array.isArray(x)) { if (x[0] === 'var' && x.length === 2 && !bound.has(x[1])) free.add(x[1]); for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) { for (const p of x.params) if (p.def) w(p.def); w(x.body); } };
  w(fn); return free;
}
const subst = (e, map) => { const w = (x) => { if (Array.isArray(x)) { if (x[0] === 'var' && x.length === 2 && map.has(x[1])) return map.get(x[1]); return x.map(y => y && typeof y === 'object' ? w(y) : y); } return x; }; return w(e); };
const hasTagAny = (t, tags) => { let f = false; const w = (x) => { if (f) return; if (Array.isArray(x)) { if (typeof x[0] === 'string' && tags.has(x[0])) { f = true; return; } for (const y of x) if (y && typeof y === 'object') w(y); } else if (x && typeof x === 'object' && x.params) w(x.body); }; w(t); return f; };
// tiny helper: function f(p1..pn){ return E }  (simple params, E has no this/arguments/closures/assignment)
function tiny(fn) {
  if (fn.params.some(p => p.pat[0] !== 'pvar' || p.def || p.rest)) return null;
  let E = null;
  if (fn.exprBody) E = fn.body; else if (Array.isArray(fn.body) && fn.body.length === 1 && fn.body[0][0] === 'return' && fn.body[0][1]) E = fn.body[0][1];
  if (!E) return null;
  if (hasTagAny(E, new Set(['this', 'args', 'fn', 'assign', 'update', 'delete', 'require', 'new', 'seq', 'opt-chain']))) return null;
  if (size(E) > 14) return null;
  return { params: fn.params.map(p => p.pat[1]), E };
}
export function inlineAndPrune(prog, protect) {
  prog = prog.slice();
  const helpers = new Map();
  for (const s of prog) if (s[0] === 'fndecl') { const t = tiny(s[2]); if (t && countAssign(prog, s[1]) === 0 && !protect.has(s[1]) && !hasTagAny(t.E, new Set()) && countVar(t.E, s[1]) === 0) helpers.set(s[1], t); }
  let inlined = 0;
  const walk = (x, callerBound) => {
    if (Array.isArray(x)) {
      let y = x.map(c => c && typeof c === 'object' ? walk(c, callerBound) : c);
      if (y[0] === 'call' && y[1][0] === 'var' && helpers.has(y[1][1]) && !y[3]) {
        const h = helpers.get(y[1][1]); const args = y[2];
        if (args.length === h.params.length && !args.some(a => a[0] === 'spread') && !callerBound.has(y[1][1])) {
          const fv = freeVars({ params: [], body: h.E }); let clash = false; for (const f of fv) if (callerBound.has(f) && !h.params.includes(f)) clash = true;
          let ok = !clash;
          const map = new Map();
          h.params.forEach((p, i) => {
            const uses = countVar(h.E, p); const a = args[i];
            const simple = LITT.has(a[0]) || a[0] === 'var';
            if (uses > 1 && !simple) ok = false;
            if (uses === 0 && !(LITT.has(a[0]) || a[0] === 'var')) ok = false;
            if (!simple && !pureSyn(a)) ok = false;
            map.set(p, a);
          });
          // an argument that reads a name must not be captured by another name in E: E has no binders, so safe
          if (ok) { inlined++; return subst(h.E, map); }
        }
      }
      return y;
    }
    if (x && typeof x === 'object' && x.params) {
      const o = { ...x }; const b = boundNames(x); for (const k of callerBound) b.add(k);
      o.params = x.params.map(p => ({ ...p, def: p.def ? walk(p.def, b) : p.def })); o.body = walk(x.body, b); return o;
    }
    return x;
  };
  // top-level statements: callerBound = names bound in that statement (function-local) plus nothing for module scope
  prog = prog.map(s => { if (s[0] === 'fndecl' && helpers.has(s[1])) return s; return walk(s, boundNames(s)); });
  bump('helpers-inlined', inlined);
  // prune unused top-level function declarations (not exported, not protected)
  let removed = 0, again = true;
  const exportedText = JSON.stringify(prog.filter(s => s[0] === 'export' || s[0] === 'export-default'));
  while (again) {
    again = false;
    for (let i = 0; i < prog.length; i++) { const s = prog[i]; if (s[0] === 'fndecl' && !protect.has(s[1]) && countVar(prog, s[1]) === 0 && !exportedText.includes(JSON.stringify(s[1]))) { prog.splice(i, 1); removed++; again = true; break; } }
  }
  bump('unused-helpers-removed', removed);
  return prog;
}
// ---- cross-module duplicate merge
export function alphaKey(fn, selfName) {
  const names = new Map(); let k = 0; const bound = boundNames(fn);
  const id = (n) => { if (!names.has(n)) names.set(n, '$' + (k++)); return names.get(n); };
  const rn = (x) => {
    if (Array.isArray(x)) {
      const g = x[0];
      if (g === 'var' && x.length === 2) return bound.has(x[1]) ? ['var', id(x[1])] : x;
      if (g === 'pvar') return ['pvar', bound.has(x[1]) ? id(x[1]) : x[1]];
      if (g === 'fndecl') return ['fndecl', id(x[1]), rn(x[2])];
      if (g === 'pobj') return ['pobj', x[1].map(q => q.map(r => r && typeof r === 'object' ? rn(r) : r)), x[2] && bound.has(x[2]) ? id(x[2]) : x[2]];
      const r = x.map(y => y && typeof y === 'object' ? rn(y) : y);
      if (g === 'mcall') r[5] = null; if (g === 'call') r[4] = null; if (g === 'new') r[3] = null;   // callee text only words V8 error messages
      return r;
    }
    if (x && typeof x === 'object' && x.params) { const o = { ...x, name: null }; o.params = x.params.map(p => ({ pat: rn(p.pat), def: p.def ? rn(p.def) : null, rest: p.rest })); o.body = rn(x.body); return o; }
    return x;
  };
  return JSON.stringify(rn(fn));
}
const isStrict = (prog) => prog.some(s => s[0] === 'directive' || s[0] === 'import' || s[0] === 'export' || s[0] === 'export-default');
// progsMap: file -> prog. returns {progs: new map, shared: {strict: prog, sloppy: prog}, groups, saved}
export function mergeDuplicates(progsMap, protectOf) {
  const cand = new Map(); // key -> [{file, idx}]
  const modNames = new Map();
  for (const [file, prog] of progsMap) {
    const top = new Set(); for (const s of prog) { if (s[0] === 'fndecl') top.add(s[1]); if ((s[0] === 'let' || s[0] === 'const' || s[0] === 'var') && s[1][0] === 'pvar') top.add(s[1][1]); if (s[0] === 'multi') for (const d of s[1]) patNames(d[1], top); if (s[0] === 'import') for (const [, l] of s[2]) top.add(l); }
    modNames.set(file, top);
  }
  for (const [file, prog] of progsMap) {
    const strict = isStrict(prog);
    prog.forEach((s, idx) => {
      if (s[0] !== 'fndecl') return; const fn = s[2];
      if (size(fn) < 8) return;
      if (countVar(fn, s[1]) > 0) return;            // recursion on own name: skipped
      if (hasTagAny(fn, new Set(['this', 'args', 'require']))) return;
      const fv = freeVars(fn); for (const f of fv) if (!GLOBALS.has(f) || modNames.get(file).has(f)) return;
      const key = (strict ? 'S' : 'L') + alphaKey(fn);
      if (!cand.has(key)) cand.set(key, []); cand.get(key).push({ file, idx, name: s[1], strict, fn });
    });
  }
  const sharedProgs = { S: [['directive', 'use strict']], L: [] };
  const out = new Map(); for (const [f, p] of progsMap) out.set(f, p.slice());
  const groups = []; let saved = 0, merged = 0; let n = 0;
  const replaceIdx = new Map();   // file -> Map idx -> stmt(s)
  for (const [key, mem] of cand) {
    if (mem.length < 2) continue;
    if (mem.some(m => protectOf(m.file).has(m.name))) continue;
    const hn = 'h' + (n++); const strictFlag = mem[0].strict ? 'S' : 'L';
    sharedProgs[strictFlag].push(['expr', ['assign', '=', ['get', ['var', 'exports'], ['str', hn], false], ['fn', { ...mem[0].fn, name: null }]]]);
    for (const m of mem) { if (!replaceIdx.has(m.file)) replaceIdx.set(m.file, new Map()); replaceIdx.get(m.file).set(m.idx, ['var', ['pvar', m.name], ['get', ['call', ['var', 'require'], [['str', strictFlag === 'S' ? '@rs1/shared-strict' : '@rs1/shared-sloppy']], false, null], ['str', hn], false]]); }
    const sz = size(mem[0].fn); groups.push({ key: hn, names: mem.map(m => m.file.split('/').slice(-4).join('/') + ':' + m.name), nodes: sz, copies: mem.length }); saved += sz * (mem.length - 1); merged += mem.length - 1;
  }
  for (const [file, mp] of replaceIdx) {
    const prog = out.get(file); const hoisted = [];
    const np = prog.map((s, i) => { if (mp.has(i)) { hoisted.push(mp.get(i)); return ['empty']; } return s; });
    // bindings go first so calls made while the module loads still see them
    const dirIdx = np.findIndex(s => s[0] !== 'directive' && s[0] !== 'import');
    const head = np.slice(0, dirIdx < 0 ? np.length : dirIdx), tail = np.slice(dirIdx < 0 ? np.length : dirIdx);
    out.set(file, [...head, ...hoisted, ...tail.filter(s => s[0] !== 'empty')]);
  }
  bump('duplicate-functions-merged', merged);
  return { progs: out, shared: sharedProgs, groups, saved };
}
