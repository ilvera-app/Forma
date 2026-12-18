'use strict';
// VERIFY (lang2 copy: Math calls; more rounding-trap inputs): for every function, run the ORIGINAL TypeScript in node and each candidate object (evaluated with JavaScript doubles); report which candidates agree bit for bit on every input.
const ts = require('typescript'); const fs = require('fs');
const [,, inp, outp, Nargs, seedArg, maxCombosArg] = process.argv;
const N = +(Nargs || 300); let seed = +(seedArg || 424242); const MAXC = +(maxCombosArg || 3000);
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const pool = [0, -0, 1, -1, 2, -2, 0.5, -0.5, 3, 7, 12, 31, 100, 365, 400, 1000, 86400000, 1.7e12, -1.7e12, 2 ** 31, 2 ** 32, 2 ** 53, 1e15, 1e21, 1e300, -1e300, 1e-300, 5e-324, Infinity, -Infinity, NaN, 1 / 3, 0.1, 0.2, 4, 100.5, 2000, 1900, 2024, 1.5, -1.5, 2.5, -2.5, -0.4, 0.4, 0.49999999999999994, -0.49999999999999994, 4503599627370495.5, -5e-324, -0.1, -4, 9];
function gen() { const r = rnd(); if (r < 0.35) return pool[Math.floor(rnd() * pool.length)]; if (r < 0.6) return Math.floor(rnd() * 2001) - 1000; if (r < 0.8) return (rnd() - 0.5) * 2 * 10 ** Math.floor(rnd() * 20); return Math.floor((rnd() - 0.5) * 4e12); }
function original(src0) {
  const src = src0.replace(/^(\s*(\/\/[^\n]*\n|\/\*[\s\S]*?\*\/))*\s*export\s+(default\s+)?/, m => m.replace(/export\s+(default\s+)?$/, ''));
  const wrap = [src, 'function ' + src, '({ ' + src + ' }).' + (src.match(/^\s*([A-Za-z_$][\w$]*)\s*\(/) || [, 'x'])[1]];
  for (const w of wrap) { try { const js = ts.transpileModule('const __f = ' + w + ';', { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText; const f = new Function(js.replace(/^"use strict";/, '') + '; return __f;')(); if (typeof f === 'function') return f; } catch (e) { } }
  return null;
}
function evalT(t, a) {
  switch (t.k) {
    case 'param': return a[t.i]; case 'num': case 'bool': return t.v; case 'neg': return -evalT(t.a, a); case 'not': return !evalT(t.a, a);
    case 'bin': { const x = evalT(t.a, a), y = evalT(t.b, a); return t.o === '+' ? x + y : t.o === '-' ? x - y : t.o === '*' ? x * y : t.o === '/' ? x / y : x % y; }
    case 'cmp': { const x = evalT(t.a, a), y = evalT(t.b, a); return { '<': x < y, '<=': x <= y, '>': x > y, '>=': x >= y, '===': x === y, '!==': x !== y }[t.o]; }
    case 'ite': return evalT(t.c, a) ? evalT(t.a, a) : evalT(t.b, a);
    case 'call': return t.b ? Math[t.f](evalT(t.a, a), evalT(t.b, a)) : Math[t.f](evalT(t.a, a));
  }
}

function toJS(t) {
  switch (t.k) {
    case 'param': return 'a[' + t.i + ']';
    case 'num': return Number.isNaN(t.v) ? 'NaN' : (t.v === Infinity ? 'Infinity' : (t.v === -Infinity ? '(-Infinity)' : (Object.is(t.v, -0) ? '(-0)' : '(' + String(t.v) + ')')));
    case 'bool': return t.v ? 'true' : 'false';
    case 'neg': return '(-' + toJS(t.a) + ')';
    case 'not': return '(!' + toJS(t.a) + ')';
    case 'bin': return '(' + toJS(t.a) + ' ' + t.o + ' ' + toJS(t.b) + ')';
    case 'cmp': return '(' + toJS(t.a) + ' ' + t.o + ' ' + toJS(t.b) + ')';
    case 'ite': return '(' + toJS(t.c) + ' ? ' + toJS(t.a) + ' : ' + toJS(t.b) + ')';
    case 'call': if (!/^(floor|ceil|round|trunc|abs|sign|sqrt|min|max)$/.test(t.f)) throw new Error('not a lang2 Math call: ' + t.f); return 'Math.' + t.f + '(' + toJS(t.a) + (t.b ? ', ' + toJS(t.b) : '') + ')';
  }
}
function compile(t) { return new Function('a', 'return ' + toJS(t) + ';'); }
function lits(t, out = []) { if (t.k === 'num' && Number.isFinite(t.v)) out.push(t.v - 1, t.v, t.v + 1, -t.v); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') lits(t[k], out); return out; }
const same = (x, y) => (typeof x === 'boolean' || typeof y === 'boolean') ? x === y : Object.is(x, y);
const fns = JSON.parse(fs.readFileSync(inp, 'utf8'), (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v);
const out = []; let noorig = 0; const tAll = process.hrtime.bigint();
let tOrig = 0n, tRun = 0n;
for (const r of fns) {
  const t0 = process.hrtime.bigint(); const f = original(r.src); tOrig += process.hrtime.bigint() - t0; const t1 = process.hrtime.bigint();
  if (!f) { noorig++; out.push(r.cands.map(() => null)); continue; }
  // inputs use literals of the candidates AND of the lifter's object (if given), so that boundary values of every candidate are exercised
  let L = []; for (const c of r.cands) lits(c, L); for (const v of (r.nums || [])) L.push(v - 1, v, v + 1, -v);
  L = [...new Set(L)];
  const args = [];
  for (let i = 0; i < N; i++) args.push(r.ptypes.map(t => (t === 'bool' || t === 'b') ? rnd() < 0.5 : (L.length && rnd() < 0.3) ? L[Math.floor(rnd() * L.length)] : gen()));
  const base = [...new Set([...L, 0, 1, -1, NaN])].slice(0, 24); const dom = r.ptypes.map(t => (t === 'bool' || t === 'b') ? [true, false] : base);
  if (dom.reduce((p, d) => p * d.length, 1) <= MAXC) { let combos = [[]]; for (const d of dom) combos = combos.flatMap(c => d.map(v => [...c, v])); for (const c of combos) args.push(c); }
  else {   // too many for all combinations: every PAIR of parameters takes every pair of boundary values, the others random
    const np = r.ptypes.length; const rv = j => dom[j][Math.floor(rnd() * dom[j].length)]; const extra = [];
    for (let i = 0; i < np; i++) for (let j = i + 1; j < np; j++) for (const x of dom[i]) for (const y of dom[j]) { const a = r.ptypes.map((t, k) => k === i ? x : k === j ? y : rv(k)); extra.push(a); }
    while (extra.length > MAXC) extra.splice(Math.floor(rnd() * extra.length), 1);
    for (const a of extra) args.push(a);
  }
  const want = args.map(a => f(...a));
  out.push(r.cands.map(c => { const g = compile(c); for (let i = 0; i < args.length; i++) if (!same(want[i], g(args[i]))) return false; if (process.env.CHECK) for (let i = 0; i < Math.min(200, args.length); i++) if (!same(evalT(c, args[i]), g(args[i]))) throw new Error('compiled differs from tree walk'); return true; }));
}
fs.writeFileSync(outp, JSON.stringify(out));
console.log('functions', fns.length, 'original not runnable', noorig, '| time: preparing original code %d ms (%d us per function), everything else %d ms'.replace('%d', Number(tOrig / 1000000n)).replace('%d', Number(tOrig / 1000n) / fns.length | 0).replace('%d', Number((process.hrtime.bigint() - tAll) / 1000000n - tOrig / 1000000n)));
