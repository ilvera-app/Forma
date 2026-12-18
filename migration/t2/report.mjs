// T2 report: two scores per library, from out files. usage: node report.mjs
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
const AI = (process.env.FORMA_MIGRATION_ROOT + '');
const table = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
const libs = [...new Set(table.map(r => r.lib))];
const tot = {}; for (const r of table) tot[r.lib] = (tot[r.lib] || 0) + 1;
// score 1
const s1 = {}, s1p = {}, s1bad = [];
for (const l of readFileSync('src1/out/rust_results.txt', 'utf8').split('\n')) { const p = l.split('\t'); if (p[0] !== 'RESULT') continue; const lib = p[1]; s1p[lib] = (s1p[lib] || 0) + 1; if (p[4] === '0') s1[lib] = (s1[lib] || 0) + 1; else s1bad.push(lib + ' ' + p[2] + ' mismatches=' + p[4]); }
// score 2
const load = (f) => existsSync(f) ? JSON.parse(readFileSync(f, 'utf8')) : null;
const A = load('ty1/out/results.json'), B = load('ty1/out/results_newchecks.json');
const fin = B || A; const s2 = {}, s2s = {}, s2c = {}, s2a = {};
for (const r of fin) { if (r.status === 'typed-pass') { s2[r.lib] = (s2[r.lib] || 0) + 1; if (r.libCovered === r.libCalls) s2s[r.lib] = (s2s[r.lib] || 0) + 1; if (r.clippy === 'clean') s2c[r.lib] = (s2c[r.lib] || 0) + 1; } }
if (A) for (const r of A) if (r.status === 'typed-pass') s2a[r.lib] = (s2a[r.lib] || 0) + 1;
const sum = (o) => Object.values(o).reduce((a, b) => a + b, 0);
let out = '| library | functions | SCORE 1 translator (0 mismatches) | SCORE 2 typed Rust (pass) | solid | clippy clean | score 2 before new checks |\n|---|---|---|---|---|---|---|\n';
for (const l of libs) out += `| ${l} | ${tot[l]} | ${s1[l] || 0} | ${s2[l] || 0} | ${s2s[l] || 0} | ${s2c[l] || 0} | ${s2a[l] || 0} |\n`;
out += `| TOTAL | ${table.length} | ${sum(s1)} | ${sum(s2)} | ${sum(s2s)} | ${sum(s2c)} | ${sum(s2a)} |\n`;
const refuted = A && B ? A.filter(a => a.status === 'typed-pass' && B.find(b => b.key === a.key && b.status !== 'typed-pass')).map(a => { const b = B.find(x => x.key === a.key); return a.key + ' -> ' + b.status + (b.mismatches && b.mismatches[0] ? ' ' + JSON.stringify(b.mismatches[0]).slice(0, 160) : '') + (b.cheatLiterals ? ' cheat=' + b.cheatLiterals : ''); }) : [];
const notPrinted = {}; for (const r of fin) if (r.status === 'not-printable') { const k = (r.reason || '').replace(/\d+/g, 'N').slice(0, 55); notPrinted[k] = (notPrinted[k] || 0) + 1; }
writeFileSync('table.md', out + '\nSCORE 1 not passing: ' + (s1bad.join('; ') || 'none') + '\n\nrefuted by new checks (' + refuted.length + '):\n' + refuted.join('\n') + '\n\nnot printable reasons:\n' + Object.entries(notPrinted).sort((a, b) => b[1] - a[1]).map(([k, v]) => v + ' ' + k).join('\n') + '\n');
console.log(readFileSync('table.md', 'utf8'));
