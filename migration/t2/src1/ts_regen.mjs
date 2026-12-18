// regenerate the recorded real outputs of one stateful function with a FRESH module state (hermetic: no hidden state from earlier cases)
import fs from 'fs'; import vm from 'vm';
import { toWire } from './ts/wire.ts';
const [lib, file, fn, casesPath] = process.argv.slice(2);
const c = JSON.parse(fs.readFileSync(casesPath, 'utf8'));
const FIXED = 1700000000000; const ctx = vm.createContext({ console }); 
const rv = (x) => { if (x === null || typeof x !== 'object') return x; if ('u' in x && Object.keys(x).length == 1) return undefined; if (x.a) return x.a.map(rv); if (x.o) { const o = {}; for (const [k, v] of x.o) o[k] = rv(v); return o } if ('d' in x) return new Date(x.d); if (x.n) return Number(x.n); return x };
const src = fs.readFileSync((process.env.FORMA_MIGRATION_ROOT + '/rb1/repos/') + lib + '/package/' + file, 'utf8').replace(/export (function|const)/g, '$1') + `\nvar __F=${fn};`;
const key = file + '::' + fn; let changed = 0;
for (const k of c[key].cases) {
  const g = vm.runInNewContext(src + '\n__F', { Date, Math, console }); // new module state per case
  const args = k.in.map(rv); let out; try { out = toWire(g(...args)); } catch (e) { out = { throw: { e: [e.name, e.message] } }; }
  const after = toWire(args); if (JSON.stringify(out) !== JSON.stringify(k.out)) changed++; k.out = out; k.after = after;
}
fs.writeFileSync(casesPath, JSON.stringify(c)); console.log('regenerated', key, 'changed outputs:', changed, 'of', c[key].cases.length);
