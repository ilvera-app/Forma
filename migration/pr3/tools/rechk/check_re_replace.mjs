// PR3 B2a check: rtlib re_replace == node String.prototype.replace/replaceAll for ONE literal regex + replacement,
// on EVERY string up to length L over an alphabet (exhaustive-bounded). usage: node check_re_replace.mjs SRC FLAGS REP L ALPHABET_JSON
import { spawnSync } from 'node:child_process';
const [src, flags, rep, L, alph] = [process.argv[2], process.argv[3], process.argv[4], Number(process.argv[5]), (process.argv[6].startsWith('@') ? JSON.parse((await import('node:fs')).readFileSync(process.argv[6].slice(1), 'utf8')) : JSON.parse(process.argv[6]))];
const U = (s) => [...Array(s.length).keys()].map(i => s.charCodeAt(i)).join(',');
const re = new RegExp(src, flags); const subs = [''];
for (let l = 1; l <= L; l++) { const prev = subs.filter(s => s.length === l - 1); for (const p of prev) for (const a of alph) subs.push(p + a); }
const lines = subs.map(s => [U(src), flags, U(s), U(rep)].join('|'));
const r = spawnSync(new URL('./rr.exe', import.meta.url).pathname.slice(1), [], { input: lines.join('\n') + '\n', encoding: 'utf8', maxBuffer: 1 << 30 });
const got = r.stdout.split('\n'); let bad = 0, ex = null;
subs.forEach((s, i) => { const want = U(flags.includes('g') ? s.replaceAll(re, rep) : s.replace(re, rep)); if (got[i] !== want) { bad++; ex = ex || { s, want, got: got[i] }; } });
console.log(JSON.stringify({ src, flags, rep, L, alphabet: alph, strings: subs.length, mismatches: bad, example: ex }));
