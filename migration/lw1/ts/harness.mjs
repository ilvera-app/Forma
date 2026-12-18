// Harness: real library function (run by node) vs the same function lifted to LW1 and run by lw1.mjs. Aimed + random inputs.
import { readFileSync, existsSync, statSync } from 'node:fs';
import { createRequire, builtinModules } from 'node:module';
import path from 'node:path';
import vm from 'node:vm';
import { fileURLToPath } from 'node:url';
import { liftSource, ts } from './lift.mjs';
import { findFns } from './find.mjs';
import * as L from './lw1.mjs';
import { paramHints, literalPool, genArgs, mkRng, clone, same } from './inputs.mjs';
// determinism: fixed clock and a resettable Math.random (both sides see the same values)
const RealDate = Date; const FIXED = 1700000000000;
globalThis.Date = class FDate extends RealDate { constructor(...a) { if (a.length === 0) super(FIXED); else super(...a); } static now() { return FIXED; } };
let rs = 123456789; export function resetRandom() { rs = 123456789; }
Math.random = () => { rs ^= rs << 13; rs >>>= 0; rs ^= rs >>> 17; rs ^= rs << 5; rs >>>= 0; return rs / 4294967296; };
const here = path.dirname(fileURLToPath(import.meta.url));
export const AI = path.resolve(here, '../..');
const DEPS = AI + '/rb1/deps/node_modules';
const depRequire0 = createRequire(AI + '/rb1/deps/x.js');
import Module from 'node:module';
const origLoad = Module._load;
Module._load = function (request, ...rest) { if (request === 'safe-buffer') return { Buffer }; return origLoad.call(this, request, ...rest); };   // harness shim: buffer-pipe needs safe-buffer, not installed
const depRequire = depRequire0;

function topNames(sf) {
  const out = [];
  for (const st of sf.statements) {
    if (ts.isFunctionDeclaration(st) && st.name) out.push(st.name.text);
    else if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) if (ts.isIdentifier(d.name)) out.push(d.name.text);
  }
  return out;
}
function resolveFile(from, name) {
  const base = path.resolve(path.dirname(from), name);
  for (const c of [base, base + '.js', base + '/index.js']) if (existsSync(c) && statSync(c).isFile()) return c;
  return null;
}
// ---- REAL side (the library as node runs it)
export function makeRealLoader() {
  const cache = new Map();
  const load = (file) => {
    file = path.resolve(file).replace(/\\/g, '/');
    if (cache.has(file)) return cache.get(file);
    const text = readFileSync(file, 'utf8');
    const sf0 = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
    const names = topNames(sf0);
    const isEsm = /^\s*(export|import)\s/m.test(text);
    let code = isEsm ? ts.transpileModule(text, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, allowJs: true } }).outputText : text;
    code += '\n;' + names.map(n => `try{__all[${JSON.stringify(n)}]=${n}}catch(e){}`).join(';');
    const mod = { exports: {}, all: {}, file }; cache.set(file, mod); resetRandom();
    const modObj = { exports: mod.exports };
    const req = (name) => {
      const bare = name.replace(/^node:/, '');
      if (builtinModules.includes(bare)) return depRequire(bare);
      if (name.startsWith('.')) { const f = resolveFile(file, name); if (!f) throw new Error('missing ' + name); return load(f).exportsObj(); }
      return depRequire(name);
    };
    const fn = new Function('require', 'module', 'exports', '__filename', '__dirname', '__all', code);
    fn(req, modObj, modObj.exports, file, path.dirname(file), mod.all);
    mod.modObj = modObj; mod.exportsObj = () => modObj.exports;
    return mod;
  };
  return { load, get(file, name) { const m = load(file); if (name === 'module.exports' || name === 'default') { const e = m.modObj.exports; return typeof e === 'function' ? e : (e && e.default); } return name in m.all ? m.all[name] : m.modObj.exports[name]; } };
}
// ---- LW1 side
export function makeLwLoader() {
  const reg = L.newRegistry(); const liftCache = new Map(); const unsup = new Map();
  const host = {
    require(spec, fromId, r) {
      const bare = spec.replace(/^node:/, '');
      if (builtinModules.includes(bare)) return depRequire(bare);
      if (spec.startsWith('.')) { const f = resolveFile(fromId, spec); if (!f) throw new Error('missing ' + spec); const m = loadFile(f); return m.cjs.exports; }
      return depRequire(spec);
    },
    importModule(spec, fromId, r) { const f = resolveFile(fromId, spec); if (!f) throw new Error('missing ' + spec); const m = loadFile(f); return m; },
  };
  function loadFile(file) {
    file = path.resolve(file).replace(/\\/g, '/');
    if (reg.has(file)) return reg.get(file);
    const text = readFileSync(file, 'utf8');
    const { prog, unsupported } = liftSource(text, file); unsup.set(file, unsupported); resetRandom();
    return L.runModule(file, prog, host, reg);
  }
  return { load: loadFile, unsup, get(file, name) { const m = loadFile(file); return L.getTop(m, name); } };
}
// ---- calling with a time limit (real side) and step cap (LW1 side)
const vctx = vm.createContext({ __f: null, __t: null, __a: null });
const vscr = new vm.Script('__f.apply(__t, __a)');
export function callReal(f, args) {
  const t0 = performance.now();
  try { vctx.__f = f; vctx.__t = undefined; vctx.__a = args; const v = vscr.runInContext(vctx, { timeout: 400 }); if (performance.now() - t0 > 4) return { v, heavy: true }; return { v }; }
  catch (e) { if (e && (e.code === 'ERR_SCRIPT_EXECUTION_TIMEOUT')) return { hang: true }; return { e }; }
  finally { vctx.__f = null; vctx.__a = null; }
}
function callLw(f, args) {
  L.ctx.steps = 0;
  try { return { v: f.apply(undefined, args) }; } catch (e) { if (e instanceof L.HangError) return { hang: true }; return { e }; }
}
const ENGINE = new Set(['TypeError', 'RangeError', 'ReferenceError', 'SyntaxError']);
function errName(e) { return e && e.constructor ? e.constructor.name : typeof e; }
function cmpErr(a, b) { // thrown values: returns 0 same, 1 same class but engine message differs, 2 different
  if (a instanceof Error && b instanceof Error) { if (a.name !== b.name && a.constructor.name !== b.constructor.name) return 2; if (a.message === b.message) return 0; return ENGINE.has(a.name) ? 1 : 2; }
  return same(a, b) ? 0 : 2;
}
// compare one function. returns stats + first mismatches
export function compareFn(realF, lwF, fnNode, sf, text, extraPool, opts = {}) {
  const hs = paramHints(fnNode, sf); const pool = literalPool(text);
  if (extraPool) { pool.strs.push(...extraPool.strs); pool.nums.push(...extraPool.nums); }
  const R = mkRng(opts.seed || 12345); const N = opts.n || 400;
  const st = { n: 0, ok: 0, bothValue: 0, bothThrow: 0, valueDistinct: new Set(), mismatches: [], errMsgDiff: 0, realHang: 0, lwCap: 0, mutOK: 0, heavy: 0 };
  for (let i = 0; i < N; i++) {
    const args = opts.aim && R.r() < 0.7 ? opts.aim(R) : genArgs(hs, R, pool);
    const a1 = clone(args), a2 = clone(args);
    resetRandom(); const r = callReal(realF, a1); if (r.hang) { st.realHang++; continue; }
    if (r.heavy) { st.heavy++; continue; }
    resetRandom(); const l = callLw(lwF, a2);
    st.n++;
    if (l.hang) { st.lwCap++; if (st.mismatches.length < 4) st.mismatches.push({ why: 'LW1 step cap hit but real function finished', args: safe(args), real: showRes(r), lw: 'cap' }); continue; }
    let ok = true, why = '';
    if (r.e !== undefined || l.e !== undefined) {
      if (!('e' in r) || !('e' in l)) { ok = false; why = 'throw-vs-value'; }
      else { const c = cmpErr(r.e, l.e); if (c === 2) { ok = false; why = 'different failure'; } else { if (c === 1) st.errMsgDiff++; st.bothThrow++; } }
    } else {
      if (!same(r.v, l.v)) { ok = false; why = 'value'; } else { st.bothValue++; try { st.valueDistinct.add(typeof r.v === 'object' ? JSON.stringify(r.v) : String(r.v)); } catch { } }
    }
    if (ok && !same(a1, a2)) { ok = false; why = 'argument mutation differs'; }
    if (ok) st.ok++; else if (st.mismatches.length < 4) st.mismatches.push({ why, args: safe(args), real: showRes(r), lw: showRes(l) });
  }
  st.distinct = st.valueDistinct.size; delete st.valueDistinct;
  return st;
}
const safe = (v) => { try { return JSON.stringify(v, (k, x) => typeof x === 'number' && !Number.isFinite(x) ? String(x) : typeof x === 'function' ? '[fn]' : x instanceof RegExp ? String(x) : x === undefined ? '[undef]' : x); } catch { return String(v); } };
const showRes = (r) => 'e' in r ? 'THROW ' + (r.e && r.e.name) + ': ' + (r.e && r.e.message) : safe(r.v);
export { findFns, ts };
