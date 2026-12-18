'use strict';
// DIFF for the MODEL's output: original TypeScript run in node  vs  the object the model built, evaluated with JavaScript doubles. Bit-exact compare.
const ts = require('typescript'); const fs = require('fs');
const inp = process.argv[2], N = +(process.argv[3] || 1000);
let seed = 424242; const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const pool = [0, -0, 1, -1, 2, -2, 0.5, -0.5, 3, 7, 12, 31, 100, 365, 400, 1000, 86400000, 1.7e12, -1.7e12, 2 ** 31, 2 ** 32, 2 ** 53, 1e15, 1e21, 1e300, -1e300, 1e-300, 5e-324, Infinity, -Infinity, NaN, 1 / 3, 0.1, 0.2, 4, 100.5, 2000, 1900, 2024];
function gen() { const r = rnd(); if (r < 0.35) return pool[Math.floor(rnd() * pool.length)]; if (r < 0.6) return Math.floor(rnd() * 2001) - 1000; if (r < 0.8) return (rnd() - 0.5) * 2 * 10 ** Math.floor(rnd() * 20); return Math.floor((rnd() - 0.5) * 4e12); }
function original(src0) {
  const src = src0.replace(/^(\s*(\/\/[^\n]*\n|\/\*[\s\S]*?\*\/))*\s*export\s+(default\s+)?/, m => m.replace(/export\s+(default\s+)?$/, ''));
  const wrap = [src, 'function ' + src, '({ ' + src + ' }).' + (src.match(/^\s*([A-Za-z_$][\w$]*)\s*\(/) || [, 'x'])[1]];
  for (const w of wrap) { try { const js = ts.transpileModule('const __f = ' + w + ';', { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText; const f = new Function(js.replace(/^"use strict";/, '') + '; return __f;')(); if (typeof f === 'function') return f; } catch (e) { } }
  throw new Error('cannot run original: ' + src.slice(0, 60));
}
function evalT(t, a) {
  switch (t.k) {
    case 'param': return a[t.i]; case 'num': case 'bool': return t.v; case 'neg': return -evalT(t.a, a); case 'not': return !evalT(t.a, a);
    case 'bin': { const x = evalT(t.a, a), y = evalT(t.b, a); return t.o === '+' ? x + y : t.o === '-' ? x - y : t.o === '*' ? x * y : t.o === '/' ? x / y : x % y; }
    case 'cmp': { const x = evalT(t.a, a), y = evalT(t.b, a); return { '<': x < y, '<=': x <= y, '>': x > y, '>=': x >= y, '===': x === y, '!==': x !== y }[t.o]; }
    case 'ite': return evalT(t.c, a) ? evalT(t.a, a) : evalT(t.b, a);
  }
}
function lits(t, out = []) { if (t.k === 'num' && Number.isFinite(t.v)) out.push(t.v - 1, t.v, t.v + 1, -t.v); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') lits(t[k], out); return out; }
const same = (x, y) => (typeof x === 'boolean' || typeof y === 'boolean') ? x === y : Object.is(x, y);
const fns = JSON.parse(fs.readFileSync(inp, 'utf8'), (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v);
let cases = 0, bad = 0, funcs = 0, badf = [], skipped = 0;
for (const r of fns) {
  if (!r.model) { skipped++; continue; }
  funcs++; const f = original(r.src); const L = lits(r.truth); let fb = 0;
  const args = [];
  for (let i = 0; i < N; i++) args.push(r.ptypes.map(t => (t === 'bool' || t === 'b') ? rnd() < 0.5 : (L.length && rnd() < 0.3) ? L[Math.floor(rnd() * L.length)] : gen()));
  const base = [...new Set([...L, 0, 1, -1, NaN])].slice(0, 24); const dom = r.ptypes.map(t => (t === 'bool' || t === 'b') ? [true, false] : base);
  if (dom.reduce((p, d) => p * d.length, 1) <= 20000) { let combos = [[]]; for (const d of dom) combos = combos.flatMap(c => d.map(v => [...c, v])); for (const c of combos) args.push(c); }
  for (const a of args) { cases++; if (!same(f(...a), evalT(r.model, a))) { bad++; fb++; } }
  if (fb) badf.push(r.name + ' ' + r.src.slice(0, 70).replace(/\n/g, ' '));
}
console.log('functions checked', funcs, 'not checked (model gave no legal object)', skipped, 'cases', cases, 'mismatches', bad, 'functions with a mismatch', badf.length);
for (const b of badf.slice(0, 8)) console.log('  MISMATCH:', b);
