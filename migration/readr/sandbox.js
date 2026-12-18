'use strict';
// SANDBOX: runs a TypeScript module (file or folder) in a fresh node vm realm.
// - outside world is trapped: console, process, require of libraries, Date, Math.random, Intl, locale methods, timers, fetch, ...
//   Any touch is recorded in __hits (even if the code catches the throw) -> the function is refused, never silently run.
// - errors made by the code (new Error / new TypeError ...) are told apart from errors made by the engine (null.x, stack overflow).
// - every call runs with a time limit.
const ts = require('typescript');
const fs = require('fs');
const path = require('path');
const vm = require('vm');
const { CODEC_SRC } = require('./codec.js');

const TRAPPED_GLOBALS = ['console', 'process', 'require', 'module', 'exports', '__dirname', '__filename', 'global', 'fetch',
  'setTimeout', 'setInterval', 'setImmediate', 'clearTimeout', 'clearInterval', 'clearImmediate', 'queueMicrotask', 'structuredClone',
  'performance', 'crypto', 'navigator', 'window', 'document', 'localStorage', 'sessionStorage', 'XMLHttpRequest', 'WebSocket', 'Buffer',
  'Intl', 'Date', 'eval', 'Function', 'SharedArrayBuffer', 'Atomics', 'WeakRef', 'FinalizationRegistry', 'WebAssembly', 'Promise'];

const PRELUDE = String.raw`(function (G) {
  const HITS = []; G.__hits = HITS;
  const MARK = {};
  function OW(name) { HITS.push(name); throw { __outside: name, mark: MARK }; }
  G.__ow = OW;
  const USER = new WeakSet();
  for (const N of ['Error', 'TypeError', 'RangeError', 'SyntaxError', 'ReferenceError', 'EvalError', 'URIError']) {
    const C = G[N];
    Object.defineProperty(G, N, { value: new Proxy(C, {
      construct(t, a, nt) { const e = Reflect.construct(t, a, nt); USER.add(e); return e; },
      apply(t, th, a) { const e = Reflect.apply(t, th, a); USER.add(e); return e; } }), writable: true, configurable: true, enumerable: false });
  }
  Math.random = function random() { OW('Math.random'); };
  for (const [obj, names, label] of [[String.prototype, ['localeCompare', 'toLocaleUpperCase', 'toLocaleLowerCase'], 'String.'],
                                     [Number.prototype, ['toLocaleString'], 'Number.'], [Array.prototype, ['toLocaleString'], 'Array.'],
                                     [Object.prototype, ['toLocaleString'], 'Object.']])
    for (const n of names) Object.defineProperty(obj, n, { value: function () { OW(label + n + ' (locale)'); }, writable: true, configurable: true });
  for (const n of ${JSON.stringify(TRAPPED_GLOBALS)})
    Object.defineProperty(G, n, { get() { OW(n); }, set(v) { OW(n); }, configurable: false, enumerable: false });
  const codec = G.__codec;
  function canonStr(e) { if (Array.isArray(e)) return '[' + e.map(canonStr).join(',') + ']'; if (e && typeof e === 'object') return '{' + Object.keys(e).sort().map(k => JSON.stringify(k) + ':' + canonStr(e[k])).join(',') + '}'; return JSON.stringify(e); }
  function encThrow(e) {
    if (e && typeof e === 'object' && e.mark === MARK) return { outside: e.__outside };
    if (e && typeof e === 'object' && USER.has(e)) return { user: { name: String(e.name), message: codec.units(String(e.message)) } };
    if (e && typeof e === 'object' && e instanceof G.Error) return { engine: String(e.name) };
    return { value: codec.enc(e) };
  }
  G.__run = function (f, inText, isVoid) {
    const args = JSON.parse(inText).map(codec.dec);
    const before = args.map(a => canonStr(codec.enc(a)));
    let out;
    try { const r = f.apply(undefined, args); out = isVoid ? {} : { ret: codec.enc(r) }; }
    catch (e) { out = { throw: encThrow(e) }; }
    const mut = [];
    for (let i = 0; i < args.length; i++) { const now = codec.enc(args[i]); if (canonStr(now) !== before[i]) mut.push([i, now]); }
    if (mut.length) out.mut = mut;
    return JSON.stringify(out);
  };
  G.__runMany = function (f, ins, isVoid) { const o = []; for (const t of ins) o.push(G.__run(f, t, isVoid)); return o; };
  G.__encExport = v => JSON.stringify(codec.enc(v));
})(globalThis);`;

// Module files: a single .ts file, or every .ts file under a folder (entry = index.ts if present).
function moduleFiles(p) {
  const st = fs.statSync(p);
  if (st.isFile()) return { root: path.dirname(path.resolve(p)), files: [path.resolve(p)], entries: [path.resolve(p)] };
  const files = [];
  (function walk(d) { for (const n of fs.readdirSync(d).sort()) { const f = path.join(d, n); if (fs.statSync(f).isDirectory()) walk(f); else if (/\.ts$/.test(n) && !/\.d\.ts$/.test(n)) files.push(path.resolve(f)); } })(p);
  const idx = files.find(f => path.basename(f) === 'index.ts' && path.dirname(f) === path.resolve(p));
  return { root: path.resolve(p), files, entries: idx ? [idx] : files };
}

class Sandbox {
  constructor(mod, timeoutMs) {
    this.mod = mod; this.timeout = timeoutMs || 2000;
    this.ctx = vm.createContext({}, { codeGeneration: { strings: false, wasm: false } });
    vm.runInContext(CODEC_SRC, this.ctx);
    vm.runInContext(PRELUDE, this.ctx);
    this.cache = new Map();
    this.script = new vm.Script('__run(__F, __IN, __V)');
    this.manyScript = new vm.Script('__runMany(__F, __INS, __V)');
    this.loadError = null;
  }
  hits() { return vm.runInContext('__hits.slice()', this.ctx); }
  clearHits() { vm.runInContext('__hits.length = 0', this.ctx); }
  resolve(name, fromFile) {
    if (!name.startsWith('.')) return null;
    const base = path.resolve(path.dirname(fromFile), name);
    for (const c of [base, base + '.ts', path.join(base, 'index.ts'), base.replace(/\.js$/, '.ts')])
      if (this.mod.files.includes(c)) return c;
    return null;
  }
  require(abs) {
    if (this.cache.has(abs)) return this.cache.get(abs).exports;
    const text = fs.readFileSync(abs, 'utf8');
    const js = ts.transpileModule(text, { fileName: abs, compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2022, esModuleInterop: false } }).outputText;
    const m = vm.runInContext('({ exports: {} })', this.ctx);
    this.cache.set(abs, m);
    const wrapper = vm.runInContext('(function (exports, require, module) {' + js + '\n})', this.ctx, { filename: abs });
    const self = this;
    const hostReq = name => { const r = self.resolve(name, abs); if (!r) return self.ctx.__ow('import of "' + name + '" (library or file outside the module)'); return self.require(r); };
    const req = vm.runInContext('(h => function require(n) { return h(n); })', this.ctx)(hostReq);
    vm.runInContext('(w, m, r) => w.call(m.exports, m.exports, r, m)', this.ctx, { timeout: this.timeout })(wrapper, m, req);
    return m.exports;
  }
  // load all entry files; returns map name -> {file, value}
  loadExports() {
    const out = new Map();
    try {
      for (const e of this.mod.entries) {
        const ex = this.require(e);
        for (const k of Object.keys(ex)) if (k !== '__esModule' && !out.has(k)) out.set(k, { file: e, value: ex[k] });
      }
    } catch (err) {
      const h = this.hits();
      this.loadError = h.length ? 'outside world at module load: ' + h.join(', ') : 'module load failed: ' + String(err && err.message || (err && err.__outside) || err);
    }
    return out;
  }
  // run f on encoded args (JSON text); returns encoded outcome object, or {hang:true}
  call(f, inText, isVoid) {
    this.ctx.__F = f; this.ctx.__IN = inText; this.ctx.__V = !!isVoid;
    try { const t = this.script.runInContext(this.ctx, { timeout: this.timeout }); if (t.length > 400000) return { big: true }; return JSON.parse(t); }
    catch (e) { if (e && /timed out/.test(String(e.message))) return { hang: true }; return { harness_error: String(e && e.message || e) }; }
  }
  // many calls in one go (a time limit per call costs about 5 ms on Windows); if the batch runs out of time, redo it one by one
  callMany(f, texts, isVoid, stopOnHang) {
    const out = [];
    for (let i = 0; i < texts.length; i += 200) {
      const part = texts.slice(i, i + 200);
      this.ctx.__F = f; this.ctx.__INS = part; this.ctx.__V = !!isVoid;
      let res = null;
      try { res = this.manyScript.runInContext(this.ctx, { timeout: this.timeout * 3 }); } catch (e) { res = null; }
      if (res) for (const t of res) out.push(t.length > 400000 ? { big: true } : JSON.parse(t));
      else for (const t of part) { const o = this.call(f, t, isVoid); out.push(o); if (o.hang && stopOnHang) { while (out.length < texts.length) out.push({ hang: true }); return out; } }
    }
    return out;
  }
  encodeValue(v) { this.ctx.__X = v; return JSON.parse(vm.runInContext('__encExport(__X)', this.ctx)); }
}
module.exports = { Sandbox, moduleFiles, TRAPPED_GLOBALS };
