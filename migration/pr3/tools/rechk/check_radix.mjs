// PR3 B8 check: printed pr3_num_to_str_radix(x, r) == node x.toString(r), random + edge doubles, radix 2..36 (not 10)
import { spawnSync } from 'node:child_process';
let s = 99; const R = () => (s = (s * 48271) % 2147483647) / 2147483647;
const hex = (x) => { const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const fromBits = (h) => { const b = new DataView(new ArrayBuffer(8)); b.setBigUint64(0, h); return b.getFloat64(0); };
const xs = [0, -0, NaN, Infinity, -Infinity, 1, -1, 0.5, 0.1, 1 / 3, 2 ** 53, 2 ** 53 + 2, 2 ** 70, 1e21, 1e300, 5e-324, 2.2250738585072014e-308, 0x10ffff, 65535, 255, 4294967295, -123.456];
for (let i = 0; i < 1114112; i += 1) xs.push(i);
for (let i = 0; i < 150000; i++) { const k = R(); xs.push(k < .3 ? (R() - .5) * 2 ** Math.floor(R() * 120 - 60) : k < .5 ? Math.floor(R() * 2 ** 53) : k < .7 ? R() : fromBits(BigInt(Math.floor(R() * 2 ** 32)) << 32n | BigInt(Math.floor(R() * 2 ** 32)))); }
const radixes = process.argv[2] ? [Number(process.argv[2])] : [2, 3, 7, 8, 16, 32, 36];
let n = 0, bad = 0, ex = null;
for (const r of radixes) {
  const lines = xs.map(x => hex(x) + ' ' + r);
  const out = spawnSync('./radix.exe', [], { input: lines.join('\n') + '\n', encoding: 'utf8', maxBuffer: 1 << 30 }).stdout.split(String.fromCharCode(13)).join('').split('\n');
  xs.forEach((x, i) => { n++; const w = x.toString(r); if (out[i] !== w) { bad++; ex = ex || { x, r, want: w, got: out[i] }; } });
}
console.log(JSON.stringify({ cases: n, radixes, mismatches: bad, example: ex }));
