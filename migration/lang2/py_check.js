'use strict';
// PY_CHECK (lang2): INDEPENDENT check of the v1 Python printer (pyprint.py) against the ORIGINAL TypeScript run in node.
// Separate from run_diff.js: its own input generator (random 64-bit patterns + every special double class), its own printer
// (pyprint.py, not print.js), its own Python driver.  Bit-exact: -0 differs from +0; every NaN counts as the same value.
// Also checks: the TypeScript printed by pyprint.py (transpiled, run in node), and the Python evaluator in moves.py.
// Usage: node py_check.js LIFTED.json OUTDIR [N per function] [seed]
const ts = require('typescript'); const fs = require('fs'); const cp = require('child_process'); const path = require('path');
const [,, LIFTED, OUT, Narg, seedArg] = process.argv;
const N = +(Narg || 3000); let s1 = BigInt(seedArg || 20261122);
const PY = process.env.PYTHON || 'python';
fs.mkdirSync(OUT, { recursive: true });
const dec = (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v;
const enc = (k, v) => (typeof v === 'number' && !Number.isFinite(v)) ? { $num: String(v) } : v;
const rowsAll = JSON.parse(fs.readFileSync(LIFTED, 'utf8'), dec);
const rows = rowsAll.map((r, id) => ({ id, name: r.name, src: r.src, obj: r.obj && (r.obj.body || r.obj) })).filter(r => r.obj);
for (const r of rows) { const o = rowsAll[r.id].obj; r.ptypes = o.ptypes; r.ret = o.body.t; }
// xorshift64* random numbers (a different generator from run_diff.js)
const M64 = (1n << 64n) - 1n;
function next64() { s1 ^= s1 >> 12n; s1 ^= (s1 << 25n) & M64; s1 ^= s1 >> 27n; return (s1 * 2685821657736338717n) & M64; }
const u01 = () => Number(next64() >> 11n) / 2 ** 53;
const buf = Buffer.alloc(8);
const fromBits = b => { buf.writeBigUInt64BE(b); return buf.readDoubleBE(); };
const bits = v => { buf.writeDoubleBE(v); return buf.toString('hex'); };
const SPECIAL = [0, -0, NaN, Infinity, -Infinity, 5e-324, -5e-324, 2.2250738585072014e-308, -2.2250738585072014e-308, 1.7976931348623157e308, -1.7976931348623157e308,
  0.5, -0.5, 1.5, -1.5, 2.5, -2.5, 0.49999999999999994, -0.49999999999999994, 0.5000000000000001, -0.5000000000000001, 4503599627370495.5, -4503599627370495.5,
  4503599627370496, -4503599627370496, 9007199254740991, 9007199254740992, -9007199254740993, 1, -1, 2, -2, 3, -3, 4, -4, 0.1, -0.1, 0.3, -0.3, 0.7, -0.7, 1e-7, -1e-7, 1e300, -1e300, 100, -100, 1e21];
function gen(lits) {
  const r = u01();
  if (r < 0.25) return SPECIAL[Math.floor(u01() * SPECIAL.length)];
  if (r < 0.40) return fromBits(next64());                              // any double at all (mostly huge or tiny)
  if (r < 0.55) return (Math.floor(u01() * 4001) - 2000) / 4;           // quarters: halves and near-halves
  if (r < 0.70) return Math.floor(u01() * 201) - 100;
  if (r < 0.85) return (u01() - 0.5) * 10 ** Math.floor(u01() * 18 - 4);
  if (lits.length) { const v = lits[Math.floor(u01() * lits.length)]; const d = [0, 0.5, -0.5, 1, -1, 0.25][Math.floor(u01() * 6)]; return u01() < 0.5 ? v + d : -(v + d); }
  return u01() * 1e6;
}
function lits(t, out = []) { if (t.k === 'num' && Number.isFinite(t.v)) out.push(t.v); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') lits(t[k], out); return out; }
function original(src0) {
  const src = src0.replace(/^\s*export\s+(default\s+)?/, '');
  for (const w of [src, 'function ' + src, '({ ' + src + ' }).' + (src.match(/^\s*([A-Za-z_$][\w$]*)\s*\(/) || [, 'x'])[1]]) {
    try { const js = ts.transpileModule('const __f = ' + w + ';', { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText; const f = new Function(js.replace(/^"use strict";/, '') + '; return __f;')(); if (typeof f === 'function') return f; } catch (e) { }
  }
  throw new Error('cannot run original ' + src.slice(0, 50));
}
const fmt = (v, ret) => ret === 'bool' ? (v === true ? 't' : v === false ? 'f' : 'NOT-A-BOOLEAN') : typeof v !== 'number' ? 'NOT-A-NUMBER' : Number.isNaN(v) ? 'NaN' : bits(v);
const lines = [], want = [];
for (const r of rows) {
  const f = original(r.src); const L = lits(r.obj);
  const add = a => { lines.push(r.id + ' ' + a.map((v, j) => r.ptypes[j] === 'bool' ? (v ? '1' : '0') : bits(v)).join(' ')); want.push(fmt(f(...a), r.ret)); };
  for (let i = 0; i < N; i++) add(r.ptypes.map(t => t === 'bool' ? u01() < 0.5 : gen(L)));
  // every pair of special values on every pair of parameters (others random)
  const np = r.ptypes.length; const SP = SPECIAL.slice(0, 23);
  for (let i = 0; i < np; i++) for (const x of (r.ptypes[i] === 'bool' ? [true, false] : SPECIAL)) add(r.ptypes.map((t, k) => k === i ? x : t === 'bool' ? u01() < 0.5 : gen(L)));
  for (let i = 0; i < np; i++) for (let j = i + 1; j < np; j++) for (const x of (r.ptypes[i] === 'bool' ? [true, false] : SP)) for (const y of (r.ptypes[j] === 'bool' ? [true, false] : SP))
    add(r.ptypes.map((t, k) => k === i ? x : k === j ? y : t === 'bool' ? u01() < 0.5 : gen(L)));
}
fs.writeFileSync(path.join(OUT, 'rows.json'), JSON.stringify(rows.map(r => ({ id: r.id, ptypes: r.ptypes, ret: r.ret, obj: r.obj })), enc));
fs.writeFileSync(path.join(OUT, 'in.txt'), lines.join('\n') + '\n');
const run = cmd => cp.execSync(cmd, { maxBuffer: 1 << 30, cwd: __dirname }).toString().replace(/\r/g, '');
console.log(run(`"${PY}" pyprint.py "${OUT}/rows.json" "${OUT}/printed.py" "${OUT}/printed.ts"`).trim());
const nameOf = id => rowsAll[id].name || ('#' + id);
let total = 0;
function cmp(label, text) {
  const g = text.trim().split('\n'); const per = {}; let bad = 0, first = null;
  if (g.length !== want.length) { console.log(label, 'LENGTH MISMATCH', g.length, want.length); total++; return; }
  for (let i = 0; i < g.length; i++) if (g[i] !== want[i]) { bad++; const id = lines[i].split(' ')[0]; per[id] = (per[id] || 0) + 1; if (!first) first = { input: lines[i], got: g[i], node: want[i] }; }
  console.log(label, 'functions', rows.length, 'cases', g.length, 'mismatches', bad, first ? JSON.stringify(first) : '');
  if (bad) console.log('   by function:', Object.entries(per).map(([id, n]) => nameOf(+id) + '=' + n).join(' '));
  total += bad;
}
cmp('Python (pyprint.py) vs node original     ', run(`"${PY}" py_driver.py "${OUT}/rows.json" "${OUT}/printed.py" < "${OUT}/in.txt"`));
cmp('Python evaluator (moves.py) vs node orig.', run(`"${PY}" py_driver.py "${OUT}/rows.json" --eval < "${OUT}/in.txt"`));
const tjs = ts.transpileModule(fs.readFileSync(path.join(OUT, 'printed.ts'), 'utf8'), { compilerOptions: { target: ts.ScriptTarget.ES2022 } }).outputText;
const mod = new Function(tjs + '; return {' + rows.map(r => 'f' + r.id).join(',') + '};')();
const byId = new Map(rows.map(r => [r.id, r]));
cmp('TypeScript (pyprint.py) vs node original ', lines.map(l => { const p = l.split(' '); const r = byId.get(+p[0]); return fmt(mod['f' + r.id](...p.slice(1).map((h, j) => r.ptypes[j] === 'bool' ? h === '1' : Buffer.from(h, 'hex').readDoubleBE())), r.ret); }).join('\n'));
console.log('PY_CHECK TOTAL MISMATCHES', total);
