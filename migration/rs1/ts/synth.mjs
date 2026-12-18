// RS1 synthetic checks: small JS snippets that contain exactly the shapes the moves target (the 181 real functions hold few of them).
// Each snippet is run by node and, after restructuring, by the LW1 evaluator on a grid of inputs. Also checks that the move really fired.
import { liftSource } from '../../lw1/ts/lift.mjs';
import * as L from '../../lw1/ts/lw1.mjs';
import { same } from '../../lw1/ts/inputs.mjs';
import { restructure } from './rules.mjs';
import { listPass, size, hooks, stats } from './stmts.mjs';
import { loopPass, lloops } from './loops.mjs';
import { inlineAndPrune, mergeDuplicates, mstats } from './modpass.mjs';
import { show } from './show.mjs';
hooks.loop = loopPass;
const SKIP = new Set(['directive', 'import', 'export', 'export-default', 'empty']);
function restructureProg(prog, protect) {
  const p = inlineAndPrune(prog, protect);
  return p.map(s => { if (SKIP.has(s[0])) return s; let cur = s; for (let r = 0; r < 2; r++) { cur = listPass(cur, cur); cur = restructure(cur).term; } return cur; });
}
const objs = [{}, { a: 1 }, { a: 2, b: 0, c: 5 }, { x: 'q', a: 3 }, { b: 'a' }];
const nums = [-3, -1, 0, 1, 2, 5, NaN, 0.5, '2', null, undefined];
const cases = [
  ['map (for-of over Object.keys)', 'function f(o){ const out=[]; for (const k of Object.keys(o)) { out.push(k+"!"); } return out; }', objs.map(o => [o]), 'for-of -> map'],
  ['filter (for-of over Object.values)', 'function f(o){ const r=[]; for (const v of Object.values(o)) { if (v>1) r.push(v); } return r; }', objs.map(o => [o]), 'for-of -> filter'],
  ['filter+map', 'function f(o){ const r=[]; for (const v of Object.values(o)) { if (v>1) r.push(v*2); } return r; }', objs.map(o => [o]), 'for-of -> filter+map'],
  ['fold sum', 'function f(o){ let s=0; for (const v of Object.values(o)) { s += v; } return s; }', objs.map(o => [o]), 'for-of -> fold (reduce)'],
  ['fold with guard throw', 'function f(o,t){ let s=t; for (const k of Object.keys(o)) { if (k==="b") { throw new TypeError("bad "+k); } s += ";"+k; } return s; }', objs.flatMap(o => [[o, 'T'], [o, '']]), 'for-of -> fold (reduce)'],
  ['some', 'function f(o){ for (const k of Object.keys(o)) { if (k==="a") return true; } return false; }', objs.map(o => [o]), 'for-of -> some'],
  ['every', 'function f(o){ for (const k of Object.keys(o)) { if (k==="a") return false; } return true; }', objs.map(o => [o]), 'for-of -> every'],
  ['if/else return -> cond', 'function f(x){ if (x>1) { return 1; } else { return 2; } }', nums.map(n => [n]), 'if-return-to-cond'],
  ['guard return -> cond', 'function f(x){ if (x>1) return "a"; return "b"; }', nums.map(n => [n]), 'guard-return-to-cond'],
  ['else after throw/return flatten', 'function f(x){ if (x===1) { return 10; } else if (x===2) { return 20; } else { const y = x; return y; } }', nums.map(n => [n]), 'flatten-else-after-exit'],
  ['mutable -> const (let x; if/else chain)', 'function f(a){ let x; if (a>1) x=1; else if (a<0) x=2; else x=3; return x+1; }', nums.map(n => [n]), 'mutable-to-const'],
  ['mutable -> const (default value)', 'function f(a){ let y=0; if (a) y=5; return y+1; }', nums.map(n => [n]), 'mutable-to-const'],
  ['inline tiny helper', 'function sq(x){ return x*x; } function f(a){ return sq(a)+sq(2); }', nums.map(n => [n]), 'helpers-inlined'],
  ['dead code + dead branch', 'function f(a){ if (false) { a = 5; } return a; a = 7; }', nums.map(n => [n]), 'dead-after-terminator'],
  ['nullish test', 'function f(x){ return x === undefined || x === null; }', [...nums, {}, 0, ''].map(n => [n]), 'nullish-test'],
  ['membership', 'function f(c){ return c === " " || c === "\\t" || c === "\\n"; }', [' ', '\t', '\n', 'x', 0, null].map(n => [n]), 'membership'],
  ['de morgan + not-eq', 'function f(a,b){ return !(a === 1 && b !== 2); }', nums.flatMap(a => [1, 2, 3].map(b => [a, b])), 'de-morgan'],
  ['compound assign', 'function f(a,n){ let p = a; p = p - n; p = p * 2; return p; }', nums.flatMap(a => [1, 2, 'z'].map(b => [a, b])), 'compound-assign'],
  ['constant folding', 'function f(a){ return a + (1/4) + (2*3); }', nums.map(n => [n]), 'const-fold'],
  ['algebra x*1, x|0 etc', 'function f(a){ return ((a|0)+0) + ((a-1)*1); }', nums.map(n => [n]), 'algebra-ieee'],
];
const run = (fn, args) => { try { return { v: fn(...args) }; } catch (e) { return { e: e && e.constructor ? e.constructor.name : 'x' }; } };
let bad = 0; const lines = [];
for (const [name, src, inputs, expect] of cases) {
  const { prog } = liftSource(src);
  const before = {}; for (const k in stats) before[k] = stats[k]; for (const k in lloops) before[k] = lloops[k]; for (const k in mstats) before[k] = mstats[k];
  const firedAll = {};
  const prog2 = restructureProg(prog, new Set(['f']));
  // rules fired in e-graph are visible by re-running restructure on the original f for reporting
  const f0 = prog.find(s => s[0] === 'fndecl' && s[1] === 'f'); const r1 = restructure(f0); for (const k in r1.fired) firedAll[k] = r1.fired[k];
  const mod = L.runModule('synth', prog2, { require() { return {}; } }, L.newRegistry()); const lf = L.getTop(mod, 'f');
  const real = new Function('"use strict";' + src + '; return f;')();
  let n = 0, mis = 0;
  for (const a of inputs) { const r = run(real, JSON.parse(JSON.stringify(a, (k, v) => v === undefined ? '__u' : typeof v === 'number' && !Number.isFinite(v) ? '__n' + v : v), (k, v) => v === '__u' ? undefined : typeof v === 'string' && v.startsWith('__n') ? Number(v.slice(3)) : v)); L.ctx.steps = 0; const l = run(lf, a); n++;
    const ok = r.e || l.e ? (r.e && l.e && r.e === l.e) : same(r.v, l.v); if (!ok) { mis++; lines.push('  MISMATCH ' + JSON.stringify(a) + ' real=' + JSON.stringify(r) + ' lw=' + JSON.stringify(l)); } }
  const after = {}; for (const k in stats) after[k] = (stats[k] || 0) - (before[k] || 0); for (const k in lloops) after[k] = (lloops[k] || 0) - (before[k] || 0); for (const k in mstats) after[k] = (mstats[k] || 0) - (before[k] || 0);
  const fired = (after[expect] > 0 || firedAll[expect] > 0 || (expect === 'if-return-to-cond' && after['flatten-else-after-exit'] > 0));
  const nb = size(f0), na = size(prog2.find(s => s[0] === 'fndecl' && s[1] === 'f'));
  lines.unshift(`${mis === 0 && fired ? 'ok  ' : 'FAIL'} ${name}: ${n} inputs, mismatches ${mis}, move "${expect}" ${fired ? 'fired' : 'DID NOT FIRE'}, nodes ${nb} -> ${na}`);
  if (mis || !fired) bad++;
  console.log(lines.splice(0).join('\n'));
  if (process.argv[2] === 'show') console.log(show(prog2.find(s => s[0] === 'fndecl' && s[1] === 'f')[2]));
}
// duplicate merge across two modules (same helper, different names, one shared copy)
{
  const A = 'function trimEnd2(s){ var n = s.length; while (n > 0 && (s[n-1] === " " || s[n-1] === "\\t")) { n--; } return s.slice(0, n); } module.exports = { g: function(t){ return trimEnd2(t) + "|"; } };';
  const B = 'function cut(str){ var m = str.length; while (m > 0 && (str[m-1] === " " || str[m-1] === "\\t")) { m--; } return str.slice(0, m); } module.exports = { h: function(t){ return "<" + cut(t); } };';
  const progs = new Map([['A', liftSource(A).prog], ['B', liftSource(B).prog]]);
  const { progs: out, shared, groups, saved } = mergeDuplicates(progs, () => new Set());
  const reg = L.newRegistry(); const host = { require(spec) { if (spec.startsWith('@rs1/shared')) { const k = spec.endsWith('strict') ? 'S' : 'L'; if (!reg.has(spec)) L.runModule(spec, shared[k], host, reg); return reg.get(spec).cjs.exports; } return {}; } };
  const a = L.runModule('A', out.get('A'), host, reg).cjs.exports.g, b = L.runModule('B', out.get('B'), host, reg).cjs.exports.h;
  const ok = a('ab \t ') === 'ab|' && b('xy  ') === '<xy' && groups.length === 1;
  if (!ok) bad++;
  console.log((ok ? 'ok   ' : 'FAIL ') + `merge duplicate helper across modules: groups ${groups.length}, nodes saved ${saved}, results equal`);
}
console.log(bad ? 'SYNTH FAILURES ' + bad : 'SYNTH: all ' + (cases.length + 1) + ' checks ok');
process.exit(bad ? 1 : 0);
