// PR5 probe: print only (no compile): node probe.mjs lib/name  -> printed Rust or the Unprint reason with stack. Uses run.mjs seeding? no: DOMAIN + obs seeds only.
import { readFileSync } from 'node:fs';
import { table, nodeOf, keyOf } from '../../t4/ty1/common.mjs';
import { liftSource } from '../../t4/lw1/ts/lift.mjs';
import { makePrinter, Unprint, fromTerm, tstr } from '../../t4/ty1/tprint.mjs';
import { DOMAIN } from '../../t4/ty1/domain.mjs';
const key = process.argv[2]; const row = table.find(r => keyOf(r) === key); const { file, text } = nodeOf(row);
const { prog } = liftSource(text, file);
const defs = {}, consts = {}; const isFn = (e) => e && e[0] === 'fn';
for (const s of prog) { if (s[0] === 'fndecl') defs[s[1]] = s[2]; else if ((s[0] === 'var' || s[0] === 'let' || s[0] === 'const') && s[1][0] === 'pvar' && s[2]) { if (isFn(s[2])) defs[s[1][1]] = s[2][1]; else consts[s[1][1]] = s[2]; } else if (s[0] === 'expr' && s[1][0] === 'assign' && isFn(s[1][3])) { const t = s[1][2]; if (t[0] === 'get' && t[2][0] === 'str') { if (t[1][1] === 'module') defs['module.exports'] = s[1][3][1]; else if (t[1][1] === 'exports') defs[t[2][1]] = s[1][3][1]; } } }
const seeds = {}; for (const [dk, dv] of Object.entries(DOMAIN)) if (dk.startsWith(row.lib + '/')) seeds[dk.slice(row.lib.length + 1)] = dv.map(fromTerm);
if (process.argv[3]) Object.assign(seeds, { [row.name]: JSON.parse(process.argv[3]).map(fromTerm) });
try { const pr = makePrinter(defs, consts, { seeds, values: {} }); const out = pr.print(row.name); console.log(out.code.split('\n').filter(l => !l.startsWith('    pub ')).join('\n').slice(-6000)); console.log('TYPES', out.types, out.retType); }
catch (e) { console.log('NP', e.message); console.log(String(e.stack).split('\n').slice(1, 9).join('\n')); }
