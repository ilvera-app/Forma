// T4 table: per library, T3 (before) / T4 (after). usage: node report4.mjs  -> table.md
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
const rd = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8'));
const t3 = rd('../t3/ty1/out/results_final_base.json');
const g3 = rd('../t3/gate/out/GATE_t3.json');
const t4 = rd('ty1/out/results_final_base.json');
const t4nc = existsSync(new URL('ty1/out/results_newchecks.json', import.meta.url)) ? rd('ty1/out/results_newchecks.json') : [];
const g4 = existsSync(new URL('gate/out/GATE_t3.json', import.meta.url)) ? rd('gate/out/GATE_t3.json') : {};
const libs = [...new Set(t3.map(r => r.lib))];
const pass = (r) => r.status === 'typed-pass', solid = (r) => pass(r) && r.libCovered === r.libCalls, clean = (r) => pass(r) && r.clippy === 'clean' && r.fmt;
const ncRefuted = new Set(t4nc.filter(r => !pass(r)).map(r => r.key));
const gp = (g, lib) => Object.entries(g).filter(([k, v]) => k.startsWith(lib + '/') && v.gate && v.gate.passed).length;
const rows = []; const T = Array(10).fill(0);
for (const lib of libs) {
  const a = t3.filter(r => r.lib === lib), b = t4.filter(r => r.lib === lib);
  const row = [lib, a.length, a.filter(pass).length, a.filter(solid).length, a.filter(clean).length, gp(g3, lib), b.filter(pass).length, b.filter(solid).length, b.filter(clean).length, b.filter(r => pass(r) && !ncRefuted.has(r.key)).length, gp(g4, lib)];
  rows.push(row); row.slice(1).forEach((x, i) => { T[i] = (T[i] || 0) + x; });
}
let md = '| library | functions | T3 typed-pass | T3 solid | T3 clean | T3 GATE | T4 typed-pass | T4 solid | T4 clippy+rustfmt clean | T4 typed-pass with new checks | T4 GATE |\n|---|---|---|---|---|---|---|---|---|---|---|\n';
for (const r of rows) md += '| ' + r.join(' | ') + ' |\n';
md += `| TOTAL | ${T.slice(0, 10).join(' | ')} |\n`;
const why = {}; for (const r of t4.filter(r => r.status === 'not-printable')) { const k = (r.reason || '').replace(/\d+/g, 'N').slice(0, 60); why[k] = (why[k] || 0) + 1; }
md += '\nT4 not-printable reasons:\n' + Object.entries(why).sort((x, y) => y[1] - x[1]).slice(0, 30).map(([k, v]) => `${v} ${k}`).join('\n') + '\n';
const bad = t4.filter(r => r.status !== 'typed-pass' && r.status !== 'not-printable'); md += '\nNot pass but printed: ' + bad.map(r => r.key + ' (' + r.status + ')').join(', ') + '\n';
const lost = t3.filter(pass).filter(r => { const x = t4.find(y => y.key === r.key); return !x || !pass(x); }).map(r => r.key); md += 'Passed in T3, not in T4: ' + (lost.join(', ') || 'none') + '\n';
const gained = t4.filter(pass).filter(r => { const x = t3.find(y => y.key === r.key); return !x || !pass(x); }).map(r => r.key); md += 'New typed-pass in T4: ' + gained.join(', ') + '\n';
md += 'New checks refuted: ' + [...ncRefuted].join(', ') + '\n';
writeFileSync(new URL('table.md', import.meta.url), md); console.log(md);
