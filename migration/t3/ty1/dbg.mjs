import { table, nodeOf, keyOf } from './common.mjs';
import { paramHints } from '../lw1/ts/inputs.mjs';
const k = process.argv[2];
for (const row of table) if (keyOf(row).includes(k)) { const { node, sf } = nodeOf(row); console.log(keyOf(row), paramHints(node, sf).map(h => [...h.hints].join('|') + ' keys:' + [...h.keys].join(','))); }
