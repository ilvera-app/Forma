// Shared node helpers for sx1: load lifted terms, run original / replaced function terms in the LW1 evaluator, generate inputs, encode values.
import { readFileSync, existsSync, statSync } from 'node:fs';
import { createRequire, builtinModules } from 'node:module';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { liftSource } from '../lw1/ts/lift.mjs';
import * as L from '../lw1/ts/lw1.mjs';
import { makeRealLoader, findFns, ts, AI, resetRandom, callReal } from '../lw1/ts/harness.mjs';
import { paramHints, literalPool, genArgs, mkRng, clone, same } from '../lw1/ts/inputs.mjs';
import { AIM } from '../lw1/ts/aim.mjs';
export { clone, same, mkRng, callReal, resetRandom, AI };

const here = path.dirname(fileURLToPath(import.meta.url));
export const TERMS = JSON.parse(readFileSync(path.join(here, 'data/terms.json'), 'utf8'));
const depRequire = createRequire(AI + '/rb1/deps/x.js');

export function findFnRef(prog, name) {
  const dot = name.split('.');
  for (const st of prog) {
    if (st[0] === 'fndecl' && st[1] === name) return { holder: st, idx: 2, fn: st[2] };
    if ((st[0] === 'const' || st[0] === 'let' || st[0] === 'var') && st[1][0] === 'pvar' && st[1][1] === name && st[2] && st[2][0] === 'fn') return { holder: st[2], idx: 1, fn: st[2][1] };
    if (st[0] === 'multi') { const r = findFnRef(st[1], name); if (r) return r; }
  }
  if (name === 'module.exports' || name === 'default') {
    for (const st of prog) {
      if (st[0] === 'export-default' && st[1][0] === 'fn') return { holder: st[1], idx: 1, fn: st[1][1] };
      if (st[0] === 'expr' && st[1][0] === 'assign' && st[1][2][0] === 'get' && st[1][2][1][1] === 'module' && st[1][3] && st[1][3][0] === 'fn') return { holder: st[1][3], idx: 1, fn: st[1][3][1] };
    }
  }
  if (dot.length === 2 && dot[0] === 'exports') {
    for (const st of prog) if (st[0] === 'expr' && st[1][0] === 'assign' && st[1][2][0] === 'get' && JSON.stringify(st[1][2][2]) === JSON.stringify(['str', dot[1]]) && st[1][3][0] === 'fn') return { holder: st[1][3], idx: 1, fn: st[1][3][1] };
  }
  return null;
}

function resolveFile(from, name) {
  const base = path.resolve(path.dirname(from), name);
  for (const c of [base, base + '.js', base + '/index.js']) if (existsSync(c) && statSync(c).isFile()) return c;
  return null;
}

// LW1 loader with an optional replacement {absFile, name, fn} for one function term
export function makeLw(replace) {
  const reg = L.newRegistry();
  const host = {
    require(spec, fromId) {
      const bare = spec.replace(/^node:/, '');
      if (builtinModules.includes(bare)) return depRequire(bare);
      if (spec.startsWith('.')) { const f = resolveFile(fromId, spec); if (!f) throw new Error('missing ' + spec); return loadFile(f).cjs.exports; }
      return depRequire(spec);
    },
    importModule(spec, fromId) { const f = resolveFile(fromId, spec); if (!f) throw new Error('missing ' + spec); return loadFile(f); },
  };
  function loadFile(file) {
    file = path.resolve(file).replace(/\\/g, '/');
    if (reg.has(file)) return reg.get(file);
    let prog;
    if (TERMS.progs[file]) prog = JSON.parse(JSON.stringify(TERMS.progs[file]));
    else prog = liftSource(readFileSync(file, 'utf8'), file).prog;
    if (replace && replace.absFile === file) {
      const ref = findFnRef(prog, replace.name);
      if (!ref) throw new Error('no fn to replace');
      ref.holder[ref.idx] = replace.fn;
    }
    resetRandom();
    return L.runModule(file, prog, host, reg);
  }
  return { get(file, name) { return L.getTop(loadFile(file), name); } };
}

// ----- inputs
const rowsByKey = new Map();
const TABLE = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
export function rowOf(i) { return TERMS.funcs[i]; }
const nodeCache = new Map();
export function nodeInfo(i) {
  if (nodeCache.has(i)) return nodeCache.get(i);
  const row = TABLE[i]; const file = TERMS.funcs[i].abs;
  const text = readFileSync(file, 'utf8');
  const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
  const fns = findFns(sf);
  const cands = fns.filter(f => f.name === row.name || (row.name === 'module.exports' && /^(module\.exports|default)$/.test(f.name)));
  const node = (cands.find(c => c.node.parameters.length === (row.types || []).length) || cands[0]).node;
  const info = { hs: paramHints(node, sf), pool: literalPool(text), key: row.lib + '/' + row.name, file, row };
  nodeCache.set(i, info); return info;
}
export function genInputs(i, n, seed, primOnly) {
  const { hs, pool, key } = nodeInfo(i); const R = mkRng(seed); const out = [];
  let guard = 0;
  while (out.length < n && guard++ < n * 20) {
    const args = (AIM[key] && R.r() < 0.5) ? AIM[key](R) : genArgs(hs, R, pool);
    if (primOnly && !args.every(isPrim)) continue;
    out.push(args);
  }
  return out;
}
const isPrim = (v) => v === undefined || v === null || ['boolean', 'number', 'string'].includes(typeof v);

// ----- encodings (shared with the python side)
export function enc(v) {
  if (v === undefined) return ['u'];
  if (v === null) return ['nl'];
  if (typeof v === 'boolean') return ['b', v];
  if (typeof v === 'number') { const b = Buffer.alloc(8); b.writeDoubleBE(v); const h = b.toString('hex'); return ['d', Number.isNaN(v) ? '7ff8000000000000' : h]; }
  if (typeof v === 'string') { const u = []; for (let k = 0; k < v.length; k++) u.push(v.charCodeAt(k)); return ['s', u]; }
  if (v instanceof Date) { const b = Buffer.alloc(8); const x = v.getTime(); b.writeDoubleBE(x); return ['dt', Number.isNaN(x) ? '7ff8000000000000' : b.toString('hex')]; }
  if (Array.isArray(v)) return ['a', v.map(enc)];
  if (typeof v === 'function') return ['fn'];
  if (v instanceof Error) return ['err', v.constructor.name, v.message];
  if (typeof v === 'object') return ['obj', Object.keys(v).map(k => [k, enc(v[k])])];
  return ['?'];
}
export function dec(e) {
  switch (e[0]) {
    case 'u': return undefined; case 'nl': return null; case 'b': return e[1];
    case 'd': return Buffer.from(e[1], 'hex').readDoubleBE();
    case 's': return String.fromCharCode(...e[1]);
    case 'obj': { const o = {}; for (const [k, v] of e[1]) o[k] = dec(v); return o; }
    case 'a': return e[1].map(dec);
    case 'dt': return new Date(Buffer.from(e[1], 'hex').readDoubleBE());
    default: throw new Error('dec ' + e[0]);
  }
}
export function callLw(f, args) {
  L.ctx.steps = 0; L.ctx.cap = 4000000;
  try { return { v: f.apply(undefined, args) }; } catch (e) { if (e instanceof L.HangError) return { hang: true }; return { e }; }
}
