import { readFileSync } from 'node:fs';
import { Real } from './real.ts';
import { Interp } from './interp.ts';
const [lib, file, name, argjson] = process.argv.slice(2);
const L = JSON.parse(readFileSync(`out/lift_${lib}.json`, 'utf8')); const u = L.units.find((u: any) => u.files.includes(file));
const real = new Real(false); const rf = real.getFn(lib, file, name);
const I = new Interp(u.fns, u.mod.items, {}, u.mod.strict);
const mk = () => eval("(" + argjson + ")");
let a = mk(), b = mk(); let r1: any, r2: any;
try { r1 = rf(...a); } catch (e: any) { r1 = 'throw ' + e.message; } try { r2 = I.menv[name](...b); } catch (e: any) { r2 = 'throw ' + e.message; }
console.log('real', r1, a, a.map((x: any) => x && typeof x === 'object' ? Object.keys(x) : 0)); console.log('conc', r2, b, b.map((x: any) => x && typeof x === 'object' ? Object.keys(x) : 0)); console.log(I.initErrors);
