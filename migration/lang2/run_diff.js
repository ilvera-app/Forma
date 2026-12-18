'use strict';
// DIFF (lang2 copy of slice/run_diff.js): original TypeScript (run in node) against the printed Python, C, JavaScript AND TypeScript, on many inputs.
// lang2 changes: file paths are arguments, more special values (rounding traps), the printed TypeScript is checked too.
// Usage: node run_diff.js LIFTED.json OUTDIR [N]
const ts = require('typescript');
const fs = require('fs');
const cp = require('child_process');
const LIFTED = process.argv[2] || 'lifted.json', OUT = process.argv[3] || 'out';
const ids = JSON.parse(fs.readFileSync(OUT + '/ids.json', 'utf8'));
const N = +(process.argv[4] || 2000);
let seed = 12345;
const rnd = () => { seed = (seed * 1103515245 + 12345) & 0x7fffffff; return seed / 0x7fffffff; };
const pool = [0, -0, 1, -1, 2, -2, 0.5, -0.5, 3, 7, 12, 31, 100, 365, 400, 1000, 86400000, 1.7e12, -1.7e12, 2 ** 31, 2 ** 32, 2 ** 53, 2 ** 53 + 2, 1e15, 1e21, 1e300, -1e300, 1e-300, 5e-324, Infinity, -Infinity, NaN, 1 / 3, 0.1, 0.2, 4, 100.5, 2000, 1900, 2024,
  // lang2: rounding and sign traps
  1.5, -1.5, 2.5, -2.5, -0.4, 0.4, -0.6, 0.6, 0.49999999999999994, -0.49999999999999994, 4503599627370495.5, -4503599627370495.5, 4503599627370497, 2 ** 52, -(2 ** 52),
  -5e-324, -0.1, 1e-7, -1e-7, 1.7976931348623157e308, -1.7976931348623157e308, -4, -9, 9, 2];
function gen() {
  const r = rnd();
  if (r < 0.35) return pool[Math.floor(rnd() * pool.length)];
  if (r < 0.6) return Math.floor(rnd() * 2001) - 1000;
  if (r < 0.7) return (Math.floor(rnd() * 2001) - 1000) / 2;          // lang2: many exact halves
  if (r < 0.85) return (rnd() - 0.5) * 2 * 10 ** Math.floor(rnd() * 20);
  return Math.floor((rnd() - 0.5) * 4e12);
}
function bits(v) { const b = Buffer.alloc(8); b.writeDoubleBE(v); return b.toString('hex'); }
function fmt(v, isbool) { if (isbool) return v ? 't' : 'f'; if (Number.isNaN(v)) return 'NaN'; return bits(v); }
function original(src0) {
  const src = src0.replace(/^\s*export\s+(default\s+)?/, '');
  const wrap = [src, 'function ' + src, '({ ' + src + ' }).' + (src.match(/^\s*([A-Za-z_$][\w$]*)\s*\(/) || [, 'x'])[1]];
  for (const w of wrap) {
    try {
      const js = ts.transpileModule('const __f = ' + w + ';', { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText;
      const f = new Function(js.replace(/^"use strict";/, '') + '; return __f;')();
      if (typeof f === 'function') return f;
    } catch (e) { /* try next wrapper */ }
  }
  throw new Error('cannot run original: ' + src.slice(0, 60));
}
const lifted = JSON.parse(fs.readFileSync(LIFTED, 'utf8'), (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v);
function lits(t, out = []) { if (t.k === 'num' && Number.isFinite(t.v)) out.push(t.v - 1, t.v, t.v + 1, -t.v, t.v + 0.5, t.v - 0.5); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') lits(t[k], out); return out; }
const funcs = ids.map(r => ({ ...r, f: original(r.src), lits: lits(lifted[r.id].obj.body) }));
const lines = [], expect = [];
const t0 = process.hrtime.bigint();
const enc = (r, a) => r.id + ' ' + a.map((v, j) => r.ptypes[j] === 'bool' ? (v ? '1' : '0') : bits(v)).join(' ');
for (const r of funcs) {
  for (let i = 0; i < N; i++) {
    const a = r.ptypes.map(t => t === 'bool' ? rnd() < 0.5 : (r.lits.length && rnd() < 0.3) ? r.lits[Math.floor(rnd() * r.lits.length)] : gen());
    lines.push(enc(r, a)); expect.push(fmt(r.f(...a), r.ret === 'bool'));
  }
}
// plus every combination of the function's own constants (and neighbours) and special values, when that is not too many
for (const r of funcs) {
  const base = [...new Set([...r.lits, 0, -0, 1, -1, NaN, 0.5, -0.5, -0.4, 2.5, -2.5, Infinity, -Infinity])].slice(0, 30);
  const dom = r.ptypes.map(t => t === 'bool' ? [true, false] : base);
  if (dom.reduce((p, d) => p * d.length, 1) > 30000) continue;
  let combos = [[]]; for (const d of dom) combos = combos.flatMap(c => d.map(v => [...c, v]));
  for (const a of combos) { lines.push(enc(r, a)); expect.push(fmt(r.f(...a), r.ret === 'bool')); }
}
const t1 = process.hrtime.bigint();
fs.writeFileSync(OUT + '/inputs.txt', lines.join('\n') + '\n');
console.log('functions', ids.length, 'cases', lines.length, 'original run ms', Number(t1 - t0) / 1e6);
function cmp(name, got) {
  const g = got.trim().split('\n');
  let bad = 0, first = null;
  if (g.length !== expect.length) { console.log(name, 'LENGTH MISMATCH', g.length, expect.length); return 1; }
  const per = {};
  for (let i = 0; i < g.length; i++) if (g[i] !== expect[i]) { bad++; const id = lines[i].split(' ')[0]; per[id] = (per[id] || 0) + 1; if (!first) first = [lines[i], g[i], expect[i]]; }
  console.log(name, 'mismatches', bad, 'of', g.length, first ? 'first ' + JSON.stringify(first) : '');
  if (bad && process.env.PERFN) console.log('   by function:', Object.entries(per).map(([id, n]) => (lifted[+id].name || id) + '=' + n).join(' '));
  return bad;
}
let bad = 0;
let tt = process.hrtime.bigint();
// Windows port: PYTHON env picks the interpreter; '\r' from Windows text-mode output is dropped before comparing.
const PY = process.env.PYTHON || 'python3';
const PROG_C = require('path').join(OUT, 'prog_c');
const runOut = cmd => cp.execSync(cmd, { maxBuffer: 1 << 30 }).toString().replace(/\r/g, '');
cp.execSync(`gcc -O2 -ffp-contract=off -o "${PROG_C}" "${OUT}/prog.c" -lm`);
console.log('C compile ms', Number(process.hrtime.bigint() - tt) / 1e6);
tt = process.hrtime.bigint();
bad += cmp('C     ', runOut(`"${PROG_C}" < "${OUT}/inputs.txt"`));
console.log('C run ms', Number(process.hrtime.bigint() - tt) / 1e6);
tt = process.hrtime.bigint();
bad += cmp('Python', runOut(`"${PY}" "${OUT}/prog.py" < "${OUT}/inputs.txt"`));
console.log('Python run ms', Number(process.hrtime.bigint() - tt) / 1e6);
const idx = new Map(ids.map(r => [r.id, r]));
function runMod(mod) {
  const o = [];
  for (const l of lines) { const p = l.split(' '); const r = idx.get(+p[0]); const a = p.slice(1).map((h, j) => r.ptypes[j] === 'bool' ? h === '1' : Buffer.from(h, 'hex').readDoubleBE()); o.push(fmt(mod['f' + r.id](...a), r.ret === 'bool')); }
  return o.join('\n');
}
// printed JS
bad += cmp('JS    ', runMod(new Function(fs.readFileSync(OUT + '/prog.js', 'utf8') + '; return {' + ids.map(r => `f${r.id}`).join(',') + '};')()));
// printed TypeScript: transpiled with the real TypeScript compiler, then run
const tsJs = ts.transpileModule(fs.readFileSync(OUT + '/prog.ts', 'utf8'), { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText;
bad += cmp('TS    ', runMod(new Function(tsJs + '; return {' + ids.map(r => `f${r.id}`).join(',') + '};')()));
console.log('TOTAL MISMATCHES', bad);
