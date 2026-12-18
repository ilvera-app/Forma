'use strict';
// DIFF: original TypeScript (run in node) against the printed Python, C and JavaScript, on many inputs.
const ts = require('typescript');
const fs = require('fs');
const cp = require('child_process');
const ids = JSON.parse(fs.readFileSync('out/ids.json', 'utf8'));
const N = +(process.argv[2] || 2000);
let seed = 12345;
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const pool = [0, -0, 1, -1, 2, -2, 0.5, -0.5, 3, 7, 12, 31, 100, 365, 400, 1000, 86400000, 1.7e12, -1.7e12, 2 ** 31, 2 ** 32, 2 ** 53, 2 ** 53 + 2, 1e15, 1e21, 1e300, -1e300, 1e-300, 5e-324, Infinity, -Infinity, NaN, 1 / 3, 0.1, 0.2, 4, 100.5, 2000, 1900, 2024];
function gen() {
  const r = rnd();
  if (r < 0.35) return pool[Math.floor(rnd() * pool.length)];
  if (r < 0.6) return Math.floor(rnd() * 2001) - 1000;
  if (r < 0.8) return (rnd() - 0.5) * 2 * 10 ** Math.floor(rnd() * 20);
  return Math.floor((rnd() - 0.5) * 4e12);
}
function bits(v) { const b = Buffer.alloc(8); b.writeDoubleBE(v); return b.toString('hex'); }
function fmt(v, isbool) { if (isbool) return v ? 't' : 'f'; if (Number.isNaN(v)) return 'NaN'; return bits(v); }
function original(src0) {
  const src = src0.replace(/^\s*export\s+(default\s+)?/, '');
  const wrap = [src, 'function ' + src, '({ ' + src + ' }).' + (src.match(/^\s*([A-Za-z_$][\w$]*)\s*\(/) || [, 'x'])[1]];
  for (const w of wrap) {
    try {
      const js = ts.transpileModule('const __f = ' + (w.startsWith('({') ? w : w) + ';', { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText;
      const f = new Function(js.replace(/^"use strict";/, '') + '; return __f;')();
      if (typeof f === 'function') return f;
    } catch (e) { /* try next wrapper */ }
  }
  throw new Error('cannot run original: ' + src.slice(0, 60));
}
const lifted = JSON.parse(fs.readFileSync('lifted.json', 'utf8'), (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v);
function lits(t, out = []) { if (t.k === 'num' && Number.isFinite(t.v)) out.push(t.v - 1, t.v, t.v + 1, -t.v); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') lits(t[k], out); return out; }
const funcs = ids.map(r => ({ ...r, f: original(r.src), lits: lits(lifted[r.id].obj.body) }));
const lines = [], expect = [];
const t0 = process.hrtime.bigint();
for (const r of funcs) {
  for (let i = 0; i < N; i++) {
    const a = r.ptypes.map(t => t === 'bool' ? rnd() < 0.5 : (r.lits.length && rnd() < 0.3) ? r.lits[Math.floor(rnd() * r.lits.length)] : gen());
    lines.push(r.id + ' ' + a.map((v, j) => r.ptypes[j] === 'bool' ? (v ? '1' : '0') : bits(v)).join(' '));
    expect.push(fmt(r.f(...a), r.ret === 'bool'));
  }
}
// plus every combination of the function's own constants (and neighbours), when that is not too many
for (const r of funcs) {
  const base = [...new Set([...r.lits, 0, 1, -1, NaN])].slice(0, 24);
  const dom = r.ptypes.map(t => t === 'bool' ? [true, false] : base);
  if (dom.reduce((p, d) => p * d.length, 1) > 20000) continue;
  let combos = [[]]; for (const d of dom) combos = combos.flatMap(c => d.map(v => [...c, v]));
  for (const a of combos) { lines.push(r.id + ' ' + a.map((v, j) => r.ptypes[j] === 'bool' ? (v ? '1' : '0') : bits(v)).join(' ')); expect.push(fmt(r.f(...a), r.ret === 'bool')); }
}
const t1 = process.hrtime.bigint();
fs.writeFileSync('out/inputs.txt', lines.join('\n') + '\n');
console.log('cases', lines.length, 'original run ms', Number(t1 - t0) / 1e6);
function cmp(name, got) {
  const g = got.trim().split('\n');
  let bad = 0, first = null;
  if (g.length !== expect.length) { console.log(name, 'LENGTH MISMATCH', g.length, expect.length); return 1; }
  for (let i = 0; i < g.length; i++) if (g[i] !== expect[i]) { bad++; if (!first) first = [lines[i], g[i], expect[i]]; }
  console.log(name, 'mismatches', bad, 'of', g.length, first ? 'first ' + JSON.stringify(first) : '');
  return bad;
}
let bad = 0;
let tt = process.hrtime.bigint();
// Windows port: PYTHON env picks the interpreter; '\r' from Windows text-mode output is dropped before comparing.
const PY = process.env.PYTHON || 'python3';
const PROG_C = require('path').join('out', 'prog_c');
const runOut = cmd => cp.execSync(cmd, { maxBuffer: 1 << 30 }).toString().replace(/\r/g, '');
cp.execSync('gcc -O2 -ffp-contract=off -o out/prog_c out/prog.c -lm');
console.log('C compile ms', Number(process.hrtime.bigint() - tt) / 1e6);
tt = process.hrtime.bigint();
bad += cmp('C     ', runOut(`"${PROG_C}" < out/inputs.txt`));
console.log('C run ms', Number(process.hrtime.bigint() - tt) / 1e6);
tt = process.hrtime.bigint();
bad += cmp('Python', runOut(`"${PY}" out/prog.py < out/inputs.txt`));
console.log('Python run ms', Number(process.hrtime.bigint() - tt) / 1e6);
// printed JS
const mod = new Function(fs.readFileSync('out/prog.js', 'utf8') + '; return {' + ids.map(r => `f${r.id}`).join(',') + '};')();
const jsOut = [];
for (const l of lines) { const p = l.split(' '); const r = ids.find(x => x.id === +p[0]); const a = p.slice(1).map((h, j) => r.ptypes[j] === 'bool' ? h === '1' : Buffer.from(h, 'hex').readDoubleBE()); jsOut.push(fmt(mod['f' + r.id](...a), r.ret === 'bool')); }
bad += cmp('JS    ', jsOut.join('\n'));
console.log('TOTAL MISMATCHES', bad);
