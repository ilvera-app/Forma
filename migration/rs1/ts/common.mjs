// RS1 common: load the 181 target functions as LW1 terms, locate them, run original vs restructured.
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { liftSource, ts } from '../../lw1/ts/lift.mjs';
import * as L from '../../lw1/ts/lw1.mjs';
import { AI, makeRealLoader, compareFn, findFns, resetRandom } from '../../lw1/ts/harness.mjs';
import { AIM } from '../../lw1/ts/aim.mjs';
import { builtinModules } from 'node:module';
import { existsSync, statSync } from 'node:fs';
export { AI, L, ts, liftSource, makeRealLoader, compareFn, findFns, AIM };
export const table = JSON.parse(readFileSync(path.join(AI, 'rb1/out/table_final.json'), 'utf8'));
export const fileOf = (row) => path.join(AI, 'rb1/repos', row.lib, 'package', row.file).split(path.sep).join('/');
const depRequire = createRequire(AI + '/rb1/deps/x.js');
function resolveFile(from, name) {
  const base = path.resolve(path.dirname(from), name);
  for (const c of [base, base + '.js', base + '/index.js']) if (existsSync(c) && statSync(c).isFile()) return c;
  return null;
}
// LW1 loader whose module programs go through transform(prog, file) first
export function makeLoader(transform, override, shared) {
  const reg = L.newRegistry(); const progs = new Map();
  const host = {
    require(spec, fromId) {
      const bare = spec.replace(/^node:/, '');
      if (spec === '@rs1/shared-strict' || spec === '@rs1/shared-sloppy') { const k = spec === '@rs1/shared-strict' ? 'S' : 'L'; if (!reg.has(spec)) L.runModule(spec, shared[k], host, reg); return reg.get(spec).cjs.exports; }
      if (builtinModules.includes(bare)) return depRequire(bare);
      if (spec.startsWith('.')) { const f = resolveFile(fromId, spec); if (!f) throw new Error('missing ' + spec); return loadFile(f).cjs.exports; }
      return depRequire(spec);
    },
    importModule(spec, fromId) { const f = resolveFile(fromId, spec); if (!f) throw new Error('missing ' + spec); return loadFile(f); },
  };
  function loadFile(file) {
    file = path.resolve(file).split(path.sep).join('/');
    if (reg.has(file)) return reg.get(file);
    const text = readFileSync(file, 'utf8');
    let { prog } = liftSource(text, file);
    progs.set(file + ':orig', prog);
    if (override && override.has(file)) prog = override.get(file); else if (transform) prog = transform(prog, file);
    progs.set(file, prog);
    resetRandom(); return L.runModule(file, prog, host, reg);
  }
  return { load: loadFile, progs, get(file, name) { return L.getTop(loadFile(file), name); } };
}
// find the Fn term of the target function in a module program
export function findTarget(prog, name) {
  const top = (nm) => {
    for (const s of prog) {
      if (s[0] === 'fndecl' && s[1] === nm) return s[2];
      if ((s[0] === 'let' || s[0] === 'const' || s[0] === 'var') && s[1][0] === 'pvar' && s[1][1] === nm && s[2] && s[2][0] === 'fn') return s[2][1];
      if (s[0] === 'multi') for (const t of s[1]) if (t[1] && t[1][0] === 'pvar' && t[1][1] === nm && t[2] && t[2][0] === 'fn') return t[2][1];
      if (s[0] === 'expr' && s[1][0] === 'assign' && s[1][1] === '=' && s[1][2][0] === 'var' && s[1][2][1] === nm && s[1][3][0] === 'fn') return s[1][3][1];
    }
    return null;
  };
  if (name === 'module.exports' || name === 'default') {
    for (const s of prog) {
      if (s[0] === 'export-default' && s[1][0] === 'fn') return s[1][1];
      if (s[0] === 'export-default' && s[1][0] === 'var') return top(s[1][1]);
      if (s[0] === 'expr' && s[1][0] === 'assign' && s[1][1] === '=') {
        const t = s[1][2]; if (t[0] === 'get' && t[1][0] === 'var' && t[1][1] === 'module' && t[2][1] === 'exports') { if (s[1][3][0] === 'fn') return s[1][3][1]; if (s[1][3][0] === 'var') return top(s[1][3][1]); }
      }
    }
    return null;
  }
  return top(name);
}
// ---- metrics over a term
const LOOPS = new Set(['while', 'dowhile', 'for', 'forof', 'forin']);
const HOF = new Set(['map', 'filter', 'reduce', 'some', 'every', 'find', 'findIndex', 'forEach', 'flatMap']);
export function metrics(fn) {
  const m = { nodes: 0, loops: 0, hof: 0, mutable: 0, ifs: 0, lets: 0 };
  const declared = new Set(), assigned = new Set();
  const params = new Set();
  const patNames = (p, out) => { if (!p || !Array.isArray(p)) return; if (p[0] === 'pvar') out.add(p[1]); else if (p[0] === 'pobj') { for (const q of p[1]) patNames(q[1], out); if (p[2]) out.add(p[2]); } else if (p[0] === 'parr') { for (const q of p[1]) patNames(q, out); if (p[2]) patNames(p[2], out); } else if (p[0] === 'pdef') patNames(p[1], out); };
  const walk = (t, depth) => {
    if (!Array.isArray(t)) { if (t && typeof t === 'object' && t.params) { for (const p of t.params) patNames(p.pat, params); walk(t.body, depth); } return; }
    if (typeof t[0] === 'string') {
      m.nodes++;
      const tg = t[0];
      if (LOOPS.has(tg)) m.loops++;
      if (tg === 'if') m.ifs++;
      if (tg === 'mcall' && typeof t[2] === 'string' && HOF.has(t[2])) m.hof++;
      if (tg === 'let' || (tg === 'var' && Array.isArray(t[1]))) { patNames(t[1], declared); m.lets++; }
      if (tg === 'forof' || tg === 'forin') { if (t[1] !== 'const') patNames(t[2], declared); }
      if (tg === 'assign' && t[2][0] === 'var') assigned.add(t[2][1]);
      if (tg === 'assign' && (t[2][0] === 'pobj' || t[2][0] === 'parr' || t[2][0] === 'pvar')) { const s = new Set(); patNames(t[2], s); for (const x of s) assigned.add(x); }
      if (tg === 'update' && t[3][0] === 'var') assigned.add(t[3][1]);
    }
    for (const x of t) if (x && typeof x === 'object') walk(x, depth + 1);
  };
  walk(fn, 0);
  const all = new Set([...declared, ...params]);
  for (const a of assigned) if (all.has(a)) m.mutable++;
  return m;
}

