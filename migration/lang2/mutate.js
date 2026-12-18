'use strict';
// MUTANTS (lang2 copy: lifted file is an argument; evaluator knows Math calls): break the object in one small way; the DIFF test must notice. (Is the test able to see mistakes?)
const fs = require('fs');
const ts = require('typescript');
const rows = JSON.parse(fs.readFileSync(process.argv[2] || 'lifted.json', 'utf8'), (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v);
const ok = rows.map((r, i) => ({ ...r, id: i })).filter(r => r.obj);
let seed = 777;
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const pool = [0, -0, 1, -1, 2, -2, 0.5, -0.5, 3, 7, 12, 31, 100, 365, 400, 1000, 86400000, 1.7e12, -1.7e12, 2 ** 31, 2 ** 53, 1e15, 1e300, -1e300, 5e-324, Infinity, -Infinity, NaN, 1 / 3, 0.1, 4, 100.5, 2000, 1900, 2024];
function gen() { const r = rnd(); if (r < 0.35) return pool[Math.floor(rnd() * pool.length)]; if (r < 0.6) return Math.floor(rnd() * 2001) - 1000; if (r < 0.8) return (rnd() - 0.5) * 2 * 10 ** Math.floor(rnd() * 20); return Math.floor((rnd() - 0.5) * 4e12); }
function evalT(t, a) {
  switch (t.k) {
    case 'param': return a[t.i]; case 'num': case 'bool': return t.v; case 'neg': return -evalT(t.a, a); case 'not': return !evalT(t.a, a);
    case 'bin': { const x = evalT(t.a, a), y = evalT(t.b, a); return t.o === '+' ? x + y : t.o === '-' ? x - y : t.o === '*' ? x * y : t.o === '/' ? x / y : x % y; }
    case 'cmp': { const x = evalT(t.a, a), y = evalT(t.b, a); return { '<': x < y, '<=': x <= y, '>': x > y, '>=': x >= y, '===': x === y, '!==': x !== y }[t.o]; }
    case 'ite': return evalT(t.c, a) ? evalT(t.a, a) : evalT(t.b, a);
    case 'call': return t.b ? Math[t.f](evalT(t.a, a), evalT(t.b, a)) : Math[t.f](evalT(t.a, a));
  }
}
function sites(t, out = []) { out.push(t); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') sites(t[k], out); return out; }
function clone(t) { return JSON.parse(JSON.stringify(t, (k, v) => (typeof v === 'number' && !Number.isFinite(v)) ? { $num: String(v) } : v), (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v); }
const flip = { '+': '-', '-': '+', '*': '+', '/': '*', '%': '/', '<': '<=', '<=': '<', '>': '>=', '>=': '>', '===': '!==', '!==': '===' };
function mutate(obj) {
  const o = clone(obj); const ss = sites(o.body); const s = ss[Math.floor(rnd() * ss.length)]; o.what = s.k + ' ' + (s.o || s.v || s.i || '') + ' under ' + JSON.stringify(Object.fromEntries(Object.entries(s).filter(([k, v]) => typeof v !== 'object'))) + ' ' + (s.k === 'ite' ? 'c=' + JSON.stringify(s.c).slice(0, 80) + ' a=' + JSON.stringify(s.a).slice(0, 60) + ' b=' + JSON.stringify(s.b).slice(0, 60) : '');
  switch (s.k) {
    case 'bin': case 'cmp': s.o = flip[s.o]; return o;
    case 'num': s.v = s.v + 1; return o;
    case 'param': if (o.nparams > 1) { s.i = (s.i + 1) % o.nparams; return o; } return null;
    case 'ite': { const x = s.a; s.a = s.b; s.b = x; return o; }
    case 'neg': { const a = s.a; Object.assign(s, a); for (const k of Object.keys(s)) if (!(k in a)) delete s[k]; return o; }
    case 'not': { const a = s.a; Object.assign(s, a); for (const k of Object.keys(s)) if (!(k in a)) delete s[k]; return o; }
    case 'bool': s.v = !s.v; return o;
  }
  return null;
}
function original(src0) {
  const src = src0.replace(/^\s*export\s+(default\s+)?/, '');
  for (const w of [src, 'function ' + src, '({ ' + src + ' }).' + (src.match(/^\s*([A-Za-z_$][\w$]*)\s*\(/) || [, 'x'])[1]]) {
    try { const js = ts.transpileModule('const __f = ' + w + ';', { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText; const f = new Function(js.replace(/^"use strict";/, '') + '; return __f;')(); if (typeof f === 'function') return f; } catch (e) { }
  }
  throw new Error('orig');
}
const same = (x, y) => (typeof x === 'number' && typeof y === 'number') ? (Number.isNaN(x) && Number.isNaN(y)) || Object.is(x, y) : x === y;
let total = 0, killed = 0; const surv = [];
for (const r of ok) {
  const f = original(r.src);
  // constants of the function itself, and their neighbours, are the places where behavior changes
  const lits = []; for (const t of sites(r.obj.body)) if (t.k === 'num' && Number.isFinite(t.v)) lits.push(t.v - 1, t.v, t.v + 1, -t.v);
  const genF = () => (lits.length && rnd() < 0.3) ? lits[Math.floor(rnd() * lits.length)] : gen();
  const ins = []; for (let i = 0; i < 2000; i++) ins.push(r.obj.ptypes.map(t => t === 'bool' ? rnd() < 0.5 : genF()));
  // every combination of the function's own constants (and neighbours), when that is not too many
  const base = [...new Set([...lits, 0, 1, -1, NaN])].slice(0, 24);
  const dom = r.obj.ptypes.map(t => t === 'bool' ? [true, false] : base);
  if (dom.reduce((p, d) => p * d.length, 1) <= 20000) { let combos = [[]]; for (const d of dom) combos = combos.flatMap(c => d.map(v => [...c, v])); ins.push(...combos); }
  for (let m = 0; m < 4; m++) {
    const mo = mutate(r.obj); if (!mo) continue; total++; mo.body.what = undefined;
    let diff = false;
    for (const a of ins) { if (!same(evalT(mo.body, a), f(...a))) { diff = true; break; } }
    if (diff) killed++; else surv.push({ id: r.id, what: mo.what });
  }
}
console.log('mutants', total, 'killed', killed, 'survived', surv.length);
for (const s of surv.slice(0, 12)) console.log(JSON.stringify(s));
// sanity: unmutated objects agree with the original in this evaluator
let base = 0; for (const r of ok) { const f = original(r.src); for (let i = 0; i < 200; i++) { const a = r.obj.ptypes.map(t => t === 'bool' ? rnd() < 0.5 : gen()); if (!same(evalT(r.obj.body, a), f(...a))) base++; } }
console.log('unmutated mismatches (must be 0):', base);
