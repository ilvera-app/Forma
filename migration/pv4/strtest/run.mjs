// PV4: exhaustive-bounded differential test of the REAL rtlib string helpers vs real node (JS built-ins). usage: node run.mjs [op ...]
import { spawnSync } from 'child_process';
import fs from 'fs';
const EXE = new URL('./h.exe', import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1');
const ALPHA = ['a', 'b', ' ', '\ud800', '\udc00'];
const es = (s) => 's:' + Array.from({ length: s.length }, (_, i) => s.charCodeAt(i)).join(',');
const buf = new DataView(new ArrayBuffer(8));
const en = (x) => { if (x !== x) return 'n:7ff8000000000000'; buf.setFloat64(0, x); return 'n:' + buf.getBigUint64(0).toString(16).padStart(16, '0'); };
const eo = (x) => x === undefined ? 'u' : en(x);
const el = (v) => 'l' + v.length + ':' + v.map((s) => es(s).slice(2)).join(';');
function strs(maxLen, alpha = ALPHA) { let out = ['']; let layer = ['']; for (let l = 1; l <= maxLen; l++) { const nx = []; for (const p of layer) for (const c of alpha) nx.push(p + c); out = out.concat(nx); layer = nx; } return out; }
const NUMS = [-Infinity, -1e300, -5, -4, -3, -2.5, -2, -1.5, -1, -0.5, -0, 0, 0.5, 1, 1.5, 2, 3, 4, 5, 6, 2 ** 32, 1e300, Infinity, NaN];
const T = {
  cat: function* () { for (const a of strs(4)) for (const b of strs(3)) yield [['cat', es(a), es(b)], es(a + b)]; },
  len: function* () { for (const a of strs(6)) yield [['len', es(a)], en(a.length)]; },
  code_at: function* () { for (const a of strs(4)) for (const n of NUMS) yield [['code_at', es(a), en(n)], en(a.length === 0 ? NaN : (() => { const c = a.charCodeAt(n); return c; })())]; },
  char_at: function* () { for (const a of strs(4)) for (const n of NUMS) yield [['char_at', es(a), en(n)], es(a.charAt(n))]; },
  index: function* () { for (const a of strs(4)) for (const n of NUMS) { const r = a[n]; yield [['index', es(a), en(n)], r === undefined ? 'u' : es(r)]; } },
  slice: function* () { for (const a of strs(4)) for (const n of NUMS) for (const b of [undefined, ...NUMS]) yield [['slice', es(a), en(n), eo(b)], es(a.slice(n, b))]; },
  substring: function* () { for (const a of strs(4)) for (const n of NUMS) for (const b of [undefined, ...NUMS]) yield [['substring', es(a), en(n), eo(b)], es(a.substring(n, b))]; },
  index_of: function* () { for (const a of strs(6)) for (const b of strs(3)) yield [['index_of', es(a), es(b)], en(a.indexOf(b))]; },
  starts_with: function* () { for (const a of strs(5)) for (const b of strs(3)) yield [['starts_with', es(a), es(b)], 'b:' + (a.startsWith(b) ? 1 : 0)]; },
  split: function* () { for (const a of strs(6)) for (const b of strs(3)) yield [['split', es(a), es(b)], el(a.split(b))]; },
  join: function* () { const S2 = strs(2); const lists = [[]]; for (const x of S2) lists.push([x]); for (const x of S2) for (const y of S2) lists.push([x, y]); for (const x of strs(1)) for (const y of strs(1)) for (const z of strs(1)) lists.push([x, y, z]);
    for (const v of lists) for (const sp of strs(2)) yield [['join', el(v), es(sp)], es(v.join(sp))]; },
  is_ws: function* () { for (let c = 0; c < 65536; c++) yield [['is_ws', String(c)], 'b:' + (String.fromCharCode(c).trim() === '' && c !== 0 ? 1 : (String.fromCharCode(c).trim() === '' ? 1 : 0))]; },
  trim: function* () { const al = ['a', ' ', '\t', ' ', ' ', '﻿', '​', '᠎']; for (const a of strs(4, al)) yield [['trim', es(a)], es(a.trim())]; },
  lower_all: function* () { for (let c = 0; c < 0x110000; c++) { if (c >= 0xd800 && c < 0xe000) continue; const s = String.fromCodePoint(c); yield [['lower', es(s)], es(s.toLowerCase())]; } },
  upper_all: function* () { for (let c = 0; c < 0x110000; c++) { if (c >= 0xd800 && c < 0xe000) continue; const s = String.fromCodePoint(c); yield [['upper', es(s)], es(s.toUpperCase())]; } },
};

const P = {
  validateStrict: [/^(0|[1-9]\d*)\.(0|[1-9]\d*)\.(0|[1-9]\d*)(?:-((?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*)(?:\.(?:0|[1-9]\d*|\d*[a-zA-Z-][0-9a-zA-Z-]*))*))?(?:\+([0-9a-zA-Z-]+(?:\.[0-9a-zA-Z-]+)*))?$/, ['0', '1', '9', '.', '-', '+', 'a', 'Z', '_', '\n'], 6],
  isNumberHex: [/^0x[0-9a-f]+$/i, ['0', 'x', 'X', 'a', 'f', 'F', 'g', 'G', '1', '9', 'K', 'ſ'], 5],
  isNumberDec: [/^[-+]?(?:\d+(?:\.\d*)?|\.\d+)(e[-+]?\d+)?$/, ['0', '1', '.', 'e', 'E', '-', '+', 'x', '\n', ' '], 6],
};
for (const [k, [re, al, L]] of Object.entries(P)) {
  const src = re.source, fl = re.flags;
  T['re_' + k] = function* () { yield [['pat', es(src), es(fl)], 'ok']; for (const s of strs(L, al)) yield [['rt', es(s)], 'b:' + (re.test(s) ? 1 : 0)]; };
  T['re1_' + k] = function* () { yield [['pat', es(src), es(fl)], 'ok']; const sk = ['', '0', '0x', '0x1', '1.', '1.1', '1.1.', '1.1.1', '1.1.1-', '1.1.1+', '-', '1e', '1e1', '.']; for (let c = 0; c < 65536; c++) for (const a of sk) for (const b of ['', '1', '0', 'a']) { const s = a + String.fromCharCode(c) + b; yield [['rt', es(s)], 'b:' + (re.test(s) ? 1 : 0)]; } };
}
function runOp(name) {
  const cases = []; const exp = [];
  for (const [c, e] of T[name]()) { cases.push(c.join('\t')); exp.push(e); }
  const t0 = Date.now();
  const r = spawnSync(EXE, [], { input: cases.join('\n') + '\n', maxBuffer: 1 << 30, encoding: 'utf8' });
  const out = r.stdout.split('\n'); let bad = 0, ex = null;
  for (let i = 0; i < exp.length; i++) if (out[i] !== exp[i]) { bad++; if (!ex) ex = { case: cases[i], rust: out[i], node: exp[i] }; }
  return { op: name, cases: exp.length, mismatches: bad, example: ex, secs: (Date.now() - t0) / 1000 };
}
const ops = process.argv.slice(2).length ? process.argv.slice(2) : Object.keys(T);
const res = ops.map(runOp); for (const r of res) console.log(JSON.stringify(r));
