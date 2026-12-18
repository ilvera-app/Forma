import * as m from './common.mjs';
import { createRequire } from 'node:module'; import fs from 'node:fs';
const R = JSON.parse(fs.readFileSync(m.AI + '/lw1/out/rust_results.json', 'utf8'));
let i = 0; const out = [];
for (const row of m.table) { const r = R[i++]; if (r.status === 'printed-pass') continue; const { node, sf } = m.nodeOf(row); out.push('=== ' + m.keyOf(row) + '  [' + r.reason + ']\n' + node.getText(sf).slice(0, 600)); }
fs.writeFileSync(m.TY + '/out/dump.txt', out.join('\n')); console.log(out.length);
