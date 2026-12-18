// PR3 B8 check: rtlib s_to_upper / s_to_lower == node toUpperCase / toLowerCase: every single code unit, every surrogate pair
// (all 2^20 astral code points), and all strings len<=3 over special-casing traps.
import { spawnSync } from 'node:child_process';
const U = (s) => [...Array(s.length).keys()].map(i => s.charCodeAt(i)).join(',');
const S = []; for (let i = 0; i < 65536; i++) S.push(String.fromCharCode(i)); for (let c = 0x10000; c <= 0x10ffff; c++) S.push(String.fromCodePoint(c));
const T = ['ß', 'İ', 'ı', 'Σ', 'σ', 'ς', 'a', ' ', 'ŉ', 'ǰ', 'ΐ', 'ﬀ', 'I', 'i', '\u0307', 'Ω', 'K', 'Å']; let lv = ['']; for (let l = 1; l <= 3; l++) { const nx = []; for (const p of lv) for (const a of T) nx.push(p + a); lv = nx; for (const x of nx) S.push(x); }
let bad = 0, ex = null, n = 0;
for (const k of ['U', 'L']) for (let c = 0; c < S.length; c += 300000) {
  const part = S.slice(c, c + 300000);
  const out = spawnSync('./case.exe', [], { input: part.map(s => k + '|' + U(s)).join('\n') + '\n', encoding: 'utf8', maxBuffer: 1 << 30 }).stdout.split(String.fromCharCode(13)).join('').split('\n');
  part.forEach((s, i) => { n++; const w = U(k === 'U' ? s.toUpperCase() : s.toLowerCase()); if (out[i] !== w) { bad++; ex = ex || { k, s: U(s), want: w, got: out[i] }; } });
}
console.log(JSON.stringify({ cases: n, mismatches: bad, example: ex }));
