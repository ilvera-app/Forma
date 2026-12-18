// make a cases file for one function from a list of JSON inputs (wire-free simple values): node ts/mkcase.ts lib file name '<json array of arg arrays>' > out
import { Real } from './real.ts';
import { toWire } from './wire.ts';
const [lib, file, name, js] = process.argv.slice(2);
const real = new Real(false); const f = real.getFn(lib, file, name);
const cases = (eval(js) as any[][]).map(a => { const args = JSON.parse(JSON.stringify(a)); let out: any; try { out = toWire(f(...args)); } catch (e: any) { out = { throw: toWire(e) }; } return { in: a.map(x => toWire(x)), out, after: toWire(a) }; });
console.log(JSON.stringify({ [file + '::' + name]: { cases } }));
