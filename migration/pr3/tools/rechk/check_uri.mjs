// PR3 B3a check: rtlib uri_decode_component / uri_encode_component == node decodeURIComponent / encodeURIComponent,
// every string up to length L over an alphabet (exhaustive-bounded). usage: node check_uri.mjs d|e L ALPHABET_JSON|@file
import { spawnSync } from 'node:child_process'; import { readFileSync } from 'node:fs';
const [k, L] = [process.argv[2], Number(process.argv[3])]; const A = process.argv[4].startsWith('@') ? JSON.parse(readFileSync(process.argv[4].slice(1), 'utf8')) : JSON.parse(process.argv[4]);
const U = (s) => [...Array(s.length).keys()].map(i => s.charCodeAt(i)).join(',');
let level = ['']; const all = [''];
for (let l = 1; l <= L; l++) { const nx = []; for (const p of level) for (const a of A) nx.push(p + a); level = nx; for (const x of nx) all.push(x); }
let bad = 0, ex = null, errs = 0; const CH = 400000;
for (let c = 0; c < all.length; c += CH) {
  const part = all.slice(c, c + CH);
  const r = spawnSync(new URL('./uri.exe', import.meta.url).pathname.slice(1), [], { input: part.map(s => k + '|' + U(s)).join('\n') + '\n', encoding: 'utf8', maxBuffer: 1 << 30 });
  const got = r.stdout.split(String.fromCharCode(13)).join('').split('\n');
  part.forEach((s, i) => { let want; try { want = U(k === 'd' ? decodeURIComponent(s) : encodeURIComponent(s)); } catch (e) { want = 'E' + e.constructor.name; errs++; } if (got[i] !== want) { bad++; ex = ex || { s, want, got: got[i] }; } });
}
console.log(JSON.stringify({ fn: k === 'd' ? 'decodeURIComponent' : 'encodeURIComponent', L, alphabet: A.length > 40 ? A.length + ' symbols' : A, strings: all.length, node_errors: errs, mismatches: bad, example: ex }));
