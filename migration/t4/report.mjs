// T3 table: per library, before (T2) / after (T3). usage: node report.mjs  -> table.md
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
const rd = (p) => JSON.parse(readFileSync(new URL(p, import.meta.url), 'utf8'));
const t2 = rd('../t2/ty1/out/results.json');
const t3base = rd('ty1/out/results_final_base.json');
const t3nc = existsSync(new URL('ty1/out/results_newchecks.json', import.meta.url)) ? rd('ty1/out/results_newchecks.json') : [];
const gate = existsSync(new URL('gate/out/GATE_t3.json', import.meta.url)) ? rd('gate/out/GATE_t3.json') : {};
const libs = [...new Set(t2.map(r => r.lib))];
const pass = (r) => r.status === 'typed-pass', solid = (r) => pass(r) && r.libCovered === r.libCalls, clean = (r) => pass(r) && r.clippy === 'clean';
const ncRefuted = new Set(t3nc.filter(r => !pass(r)).map(r => r.key));
const rows = []; const T = { n: 0, b: [0, 0, 0], a: [0, 0, 0], nc: 0, g: 0 };
for (const lib of libs) {
  const a = t2.filter(r => r.lib === lib), b = t3base.filter(r => r.lib === lib);
  const ncPass = b.filter(r => pass(r) && !ncRefuted.has(r.key)).length;
  const g = Object.entries(gate).filter(([k, v]) => k.startsWith(lib + '/') && v.gate && v.gate.passed).length;
  const row = [lib, a.length, a.filter(pass).length, a.filter(solid).length, a.filter(clean).length, b.filter(pass).length, b.filter(solid).length, b.filter(clean).length, ncPass, g];
  rows.push(row); T.n += row[1]; T.b[0] += row[2]; T.b[1] += row[3]; T.b[2] += row[4]; T.a[0] += row[5]; T.a[1] += row[6]; T.a[2] += row[7]; T.nc += row[8]; T.g += row[9];
}
let md = '| library | functions | T2 typed-pass | T2 solid | T2 clippy clean | T3 typed-pass | T3 solid | T3 clippy clean (and rustfmt) | T3 typed-pass with new checks | T3 CP1 GATE pass |\n|---|---|---|---|---|---|---|---|---|---|\n';
for (const r of rows) md += '| ' + r.join(' | ') + ' |\n';
md += `| TOTAL | ${T.n} | ${T.b[0]} | ${T.b[1]} | ${T.b[2]} | ${T.a[0]} | ${T.a[1]} | ${T.a[2]} | ${T.nc} | ${T.g} |\n`;
const why = {}; for (const r of t3base.filter(r => r.status === 'not-printable')) { const k = (r.reason || '').replace(/\d+/g, 'N').slice(0, 60); why[k] = (why[k] || 0) + 1; }
md += '\nT3 not-printable reasons:\n' + Object.entries(why).sort((x, y) => y[1] - x[1]).slice(0, 25).map(([k, v]) => `${v} ${k}`).join('\n') + '\n';
const bad = t3base.filter(r => r.status !== 'typed-pass' && r.status !== 'not-printable'); md += '\nNot pass but printed: ' + bad.map(r => r.key + ' (' + r.status + ')').join(', ') + '\n';
md += 'New checks refuted: ' + [...ncRefuted].join(', ') + '\n';
writeFileSync(new URL('table.md', import.meta.url), md); console.log(md);
