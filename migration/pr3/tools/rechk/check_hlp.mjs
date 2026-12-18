// PR3 B6 check: printed pr3_parse_float == node parseFloat, pr3_replace_lit == node s.replace(str, str) (no $), exhaustive-bounded.
// usage: node check_hlp.mjs F L ALPHA_JSON  |  node check_hlp.mjs R L ALPHA_JSON   (R: all (s, pat, rep) triples from the strings up to L)
import { spawnSync } from 'node:child_process';
const [k, L] = [process.argv[2], Number(process.argv[3])]; const A = process.argv[4].startsWith('@') ? JSON.parse((await import('node:fs')).readFileSync(process.argv[4].slice(1), 'utf8')) : JSON.parse(process.argv[4]);
const U = (s) => [...Array(s.length).keys()].map(i => s.charCodeAt(i)).join(',');
const hex = (x) => { if (Number.isNaN(x)) return 'NaN'; const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
let level = [''], all = ['']; for (let l = 1; l <= L; l++) { const nx = []; for (const p of level) for (const a of A) nx.push(p + a); level = nx; for (const x of nx) all.push(x); }
let cases;
if (k === 'F') { cases = all.map(s => ({ line: 'F|' + U(s), want: hex(parseFloat(s)), s })); const R = (() => { let x = 7; return () => (x = (x * 48271) % 2147483647) / 2147483647; })();
  for (let i = 0; i < 200000; i++) { const d = () => String(Math.floor(R() * 10)); let s = ''; const n = 1 + Math.floor(R() * 25); for (let j = 0; j < n; j++) s += d(); if (R() < .6) s = s.slice(0, Math.floor(R() * s.length)) + '.' + s.slice(Math.floor(R() * s.length)); if (R() < .5) s += 'e' + (R() < .5 ? '-' : '') + Math.floor(R() * 400); cases.push({ line: 'F|' + U(s), want: hex(parseFloat(s)), s }); } }
else { cases = []; for (const s of all) for (const p of all.slice(0, 40)) for (const r of ['', 'x', '.', 'ab']) cases.push({ line: ['R', U(s), U(p), U(r)].join('|'), want: U(s.replace(p, r)), s: [s, p, r] }); }
const out = spawnSync('./hlp.exe', [], { input: cases.map(c => c.line).join('\n') + '\n', encoding: 'utf8', maxBuffer: 1 << 30 }).stdout.split(String.fromCharCode(13)).join('').split('\n');
let bad = 0, ex = null; cases.forEach((c, i) => { if (out[i] !== c.want) { bad++; ex = ex || { s: c.s, want: c.want, got: out[i] }; } });
console.log(JSON.stringify({ mode: k === 'F' ? 'parseFloat' : 'replace(str,str)', L, A, cases: cases.length, mismatches: bad, example: ex }));
