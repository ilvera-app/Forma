// PR3 B4 check: rtlib re_replace_fn (t4 closure shape) + t4 escape_replacer == node str.replace(regex, escapeReplacer) (real library
// function), and rtlib re_test == node regex.test; every string up to length L over an alphabet. usage: node check_rfn.mjs SRC FLAGS L ALPHA [T]
import { spawnSync } from 'node:child_process'; import { readFileSync } from 'node:fs';
const [src, flags, L] = [process.argv[2], process.argv[3], Number(process.argv[4])]; const A = JSON.parse(process.argv[5]); const T = process.argv[6] === 'T';
const lib = readFileSync((process.env.FORMA_MIGRATION_ROOT + '/rb1/repos/jsonpointer/package/jsonpointer.js'), 'utf8');
const escapeReplacer = new Function(lib.match(/function escapeReplacer[\s\S]*?\n}\n/)[0] + '; return escapeReplacer')();
const U = (s) => [...Array(s.length).keys()].map(i => s.charCodeAt(i)).join(',');
let level = [''], all = ['']; for (let l = 1; l <= L; l++) { const nx = []; for (const p of level) for (const a of A) nx.push(p + a); level = nx; for (const x of nx) all.push(x); }
const r = spawnSync('./rfn.exe', [], { input: all.map(s => [U(src), flags, U(s), T ? 'T' : 'R'].join('|')).join('\n') + '\n', encoding: 'utf8', maxBuffer: 1 << 30 });
const got = r.stdout.split(String.fromCharCode(13)).join('').split('\n'); let bad = 0, ex = null, thr = 0;
all.forEach((s, i) => { let want; const re = new RegExp(src, flags); if (T) want = String(re.test(s)); else { try { want = U(s.replace(re, escapeReplacer)); } catch (e) { thr++; want = 'E' + e.constructor.name + '|' + U(e.message); } } if (got[i] !== want) { bad++; ex = ex || { s, want, got: got[i] }; } });
console.log(JSON.stringify({ src, flags, mode: T ? 'test' : 'replace+escapeReplacer', L, A, strings: all.length, throws: thr, mismatches: bad, example: ex }));
