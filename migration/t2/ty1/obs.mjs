// ty1 OBSERVE: run the REAL library functions (instrumented at entry) on aimed, well-typed inputs; record the arguments of every call
// made by library code itself (nested calls = "library's own calls") and of the driver calls. -> out/obs.json
import { readFileSync, writeFileSync, existsSync, statSync } from 'node:fs';
import { createRequire, builtinModules } from 'node:module';
import path from 'node:path';
import { table, nodeOf, keyOf, ts, AI, TY } from './common.mjs';
import { findFns, callReal, resetRandom } from '../lw1/ts/harness.mjs';
import { paramHints, literalPool, genValue, mkRng, clone } from '../lw1/ts/inputs.mjs';
import { AIM } from '../lw1/ts/aim.mjs';
import { tyOf, join } from './types.mjs';
const N = Number(process.argv[2] || 250);
const depRequire = createRequire(AI + '/rb1/deps/x.js');
const rec = new Map();   // id -> {lib, drv}
let expectEntry = false;
const jsonSafe = (v) => { try { return JSON.stringify(v, (k, x) => x === undefined ? '__undef' : typeof x === 'number' && !Number.isFinite(x) ? '__' + x : typeof x === 'function' ? '__fn' : x instanceof RegExp ? '__re' : typeof x === 'bigint' ? '__big' : x); } catch { return null; } };
const fresh = () => ({ n: 0, params: [], arity: new Map(), samples: [], seen: new Set() });
globalThis.__OBS = (id, args) => {
  const a = Array.from(args); const who = expectEntry ? 'drv' : 'lib'; expectEntry = false;
  let r = rec.get(id); if (!r) rec.set(id, r = { lib: fresh(), drv: fresh() });
  const s = r[who]; s.n++; s.arity.set(a.length, (s.arity.get(a.length) || 0) + 1);
  a.forEach((v, i) => { s.params[i] = s.params[i] === undefined ? tyOf(v) : join(s.params[i], tyOf(v)); });
  if (s.samples.length < 40) { const j = jsonSafe(a); if (j && !s.seen.has(j)) { s.seen.add(j); s.samples.push(j); } }
};
function instrument(file, text) {
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
  const fns = findFns(sf); const seen = new Set(); const ins = [];
  for (const { node } of fns) {
    const st = node.getStart(sf); if (seen.has(st)) continue; seen.add(st);
    const id = file + '@' + st;
    const simple = node.parameters.every(p => ts.isIdentifier(p.name) && !p.dotDotDotToken);
    const arrow = ts.isArrowFunction(node);
    if (arrow && !simple) continue;
    const argsE = arrow ? '[' + node.parameters.map(p => p.name.text).join(',') + ']' : 'arguments';
    const pro = `__OBS(${JSON.stringify(id)},${argsE});`;
    if (node.body && ts.isBlock(node.body)) ins.push({ pos: node.body.getStart(sf) + 1, text: pro });
    else if (node.body) { ins.push({ pos: node.body.getStart(sf), text: '{' + pro + 'return (' }); ins.push({ pos: node.body.end, text: ');}' }); }
  }
  ins.sort((a, b) => b.pos - a.pos); let out = text; for (const i of ins) out = out.slice(0, i.pos) + i.text + out.slice(i.pos);
  return out;
}
function topNames(sf) { const out = []; for (const st of sf.statements) { if (ts.isFunctionDeclaration(st) && st.name) out.push(st.name.text); else if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) if (ts.isIdentifier(d.name)) out.push(d.name.text); } return out; }
function resolveFile(from, name) { const base = path.resolve(path.dirname(from), name); for (const c of [base, base + '.js', base + '/index.js']) if (existsSync(c) && statSync(c).isFile()) return c; return null; }
const cache = new Map();
export function loadInstr(file) {
  file = path.resolve(file).split(path.sep).join('/');
  if (cache.has(file)) return cache.get(file);
  const text0 = readFileSync(file, 'utf8');
  const text = instrument(file, text0);
  const sf0 = ts.createSourceFile(file, text0, ts.ScriptTarget.Latest, true, ts.ScriptKind.JS);
  const names = topNames(sf0);
  const isEsm = /^\s*(export|import)\s/m.test(text0);
  let code = isEsm ? ts.transpileModule(text, { compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020, allowJs: true } }).outputText : text;
  code += '\n;' + names.map(n => `try{__all[${JSON.stringify(n)}]=${n}}catch(e){}`).join(';');
  const mod = { all: {}, file }; cache.set(file, mod);
  const modObj = { exports: {} };
  const req = (name) => { const bare = name.replace(/^node:/, ''); if (builtinModules.includes(bare)) return depRequire(bare); if (name.startsWith('.')) { const f = resolveFile(file, name); if (!f) throw new Error('missing ' + name); return loadInstr(f).modObj.exports; } return depRequire(name); };
  new Function('require', 'module', 'exports', '__filename', '__dirname', '__all', code)(req, modObj, modObj.exports, file, path.dirname(file), mod.all);
  mod.modObj = modObj; return mod;
}
export function getFn(file, name) { const m = loadInstr(file); if (name === 'module.exports' || name === 'default') { const e = m.modObj.exports; return typeof e === 'function' ? e : e && e.default; } return name in m.all ? m.all[name] : m.modObj.exports[name]; }
function wellTyped(hs, R, pool, aim) {
  if (aim && R.r() < 0.7) return aim(R);
  return hs.map(h => { const ks = h.hints.size ? [...h.hints] : ['str', 'num']; return genValue(R.pick(ks), R, pool, h.keys); });
}
if (process.argv[1].endsWith('obs.mjs')) {
  const out = {};
  for (const row of table) {
    const { file, text, sf, node } = nodeOf(row); const k = keyOf(row);
    let f; try { f = getFn(file, row.name); } catch (e) { out[k] = { error: String(e).slice(0, 200) }; continue; }
    const st = node.getStart(sf); const id = path.resolve(file).split(path.sep).join('/') + '@' + st;
    if (typeof f !== 'function') { out[k] = { id, error: 'no function' }; continue; }
    const hs = paramHints(node, sf); const pool = literalPool(text); const R = mkRng(777); let calls = 0, thrown = 0;
    for (let i = 0; i < N; i++) {
      const args = wellTyped(hs, R, pool, AIM[row.lib + '/' + row.name]); const a1 = clone(args);
      resetRandom(); expectEntry = true; const r = callReal(f, a1); expectEntry = false; calls++; if (r.e !== undefined) thrown++;
    }
    out[k] = { id, name: row.name, arity: node.parameters.length, calls, thrown };
  }
  const res = {};
  for (const [k, o] of Object.entries(out)) { const r = rec.get(o.id); const pack = (s) => s ? { n: s.n, params: s.params, arity: Object.fromEntries(s.arity), samples: s.samples } : null; res[k] = { ...o, lib: r ? pack(r.lib) : null, drv: r ? pack(r.drv) : null }; }
  writeFileSync(TY + '/out/obs.json', JSON.stringify(res, null, 1));
  let withLib = 0; for (const o of Object.values(res)) if (o.lib && o.lib.n) withLib++;
  console.log('functions', Object.keys(res).length, 'with library-own calls observed', withLib);
}
