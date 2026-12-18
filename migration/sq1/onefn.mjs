// sq1/onefn.mjs <lib> <fnKey>: replay ALL recorded cases of one function as 1-step sequences (recorded want), print the failing ones
import { libMeta, toRustLine, runRust } from './lib.mjs';
const [lib, key] = process.argv.slice(2); const meta = libMeta(lib);
const cs = (meta.byFn.get(key) || []).filter(c => !c.nd && !JSON.stringify(c.out).includes('$any'));
const L = [], C = [];
for (const c of cs) { const t = toRustLine(lib, 'dyn', [{ fn: key, args: c.in.map(w => ({ v: w })) }], [{ out: c.out, after: c.after }], 1); if (t.n === 1) { L.push(t.line); C.push(c); } }
const rr = runRust(L); let bad = 0;
rr.forEach((r, i) => { if (r.status !== 'same') { bad++; if (bad <= 5) console.log(JSON.stringify(C[i].in).slice(0, 300), '\n  want', (r.want || '').slice(0, 300), '\n  got ', (r.got || r.detail || '').slice(0, 300)); } });
console.log('cases', cs.length, 'run', rr.length, 'bad', bad);
