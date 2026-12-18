import { readFileSync, writeFileSync } from 'node:fs';
import { AI, TY, table, keyOf } from './common.mjs';
const R = JSON.parse(readFileSync(TY + '/out/results.json', 'utf8'));
const B = JSON.parse(readFileSync(AI + '/lw1/out/rust_results.json', 'utf8'));
const base = new Set(B.filter(x => x.status === 'printed-pass').map((x, i) => x.lib + '/' + x.name));
const passes = R.filter(r => r.status === 'typed-pass');
const full = passes.filter(r => r.libCalls === 0 || r.libCovered === r.libCalls);
const clean = passes.filter(r => r.clippy === 'clean');
const lines = [];
lines.push('total ' + R.length + ' typed-pass ' + passes.length + ' (library calls fully covered: ' + full.length + ', clippy clean: ' + clean.length + ')');
const baseNow = [...base].filter(k => passes.some(p => p.key === k || p.key.startsWith(k)));
lines.push('baseline 21 still pass: ' + baseNow.length + '; baseline lost: ' + [...base].filter(k => !passes.some(p => p.key.startsWith(k))).join(', '));
lines.push('NEW (not in baseline): ' + passes.filter(p => ![...base].some(k => p.key.startsWith(k))).map(p => p.key).join(', '));
lines.push('\nkey | params -> ret | throws | n | lib covered | clippy');
for (const p of passes) lines.push(`${p.key} | (${p.params.join(', ')}) -> ${p.ret} | ${p.throws ? 'Result' : 'plain'} | ${p.ok}/${p.n} dist=${p.distinct} | ${p.libCovered}/${p.libCalls} | ${p.clippy}`);
lines.push('\nPartial lib coverage:'); for (const p of passes) if (p.libCalls && p.libCovered < p.libCalls) lines.push(p.key + ' ' + p.libCovered + '/' + p.libCalls);
const why = {}; for (const r of R.filter(r => r.status === 'not-printable')) { const k = (r.reason || '').replace(/\d+/g, 'N').replace(/ on an undetermined type/, ' undetermined').slice(0, 50); why[k] = (why[k] || 0) + 1; }
lines.push('\nBlockers:'); for (const [k, v] of Object.entries(why).sort((a, b) => b[1] - a[1])) lines.push(v + '  ' + k);
writeFileSync(TY + '/out/analysis.txt', lines.join('\n')); console.log(lines.join('\n'));
