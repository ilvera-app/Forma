// PR3: node Math.pow vs V8 13.6 fdlibm legacy::pow (g++ build of pv4/ref/ieee754_136.cc) vs Rust powf, on N random + special inputs
import { spawnSync } from 'node:child_process';
const N = Number(process.argv[2] || 200000); let seed = 12345; const rnd = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const hex = (x) => { const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const fromHex = (h) => { const b = new DataView(new ArrayBuffer(8)); b.setBigUint64(0, BigInt('0x' + h)); return b.getFloat64(0); };
const sp = [0, -0, 1, -1, 2, -2, 0.5, 2.4, 1 / 2.4, 3, 1 / 3, 10, 0.1, NaN, Infinity, -Infinity, 1e-300, 1e300, 5e-324, 1.0000000001, 0.9999999999, 7, 1.5, 100, 255];
const xs = [], ys = [];
for (const a of sp) for (const b of sp) { xs.push(a); ys.push(b); }
for (let i = 0; i < N; i++) {
  const k = rnd(); let x, y;
  if (k < 0.3) { x = rnd() * 2; y = 2.4; } else if (k < 0.5) { x = (rnd() - 0.5) * 200; y = Math.floor((rnd() - 0.5) * 20); }
  else if (k < 0.8) { x = rnd() * 10; y = (rnd() - 0.5) * 10; } else { x = fromHex([...Array(16)].map(() => '0123456789abcdef'[Math.floor(rnd() * 16)]).join('')); y = fromHex([...Array(16)].map(() => '0123456789abcdef'[Math.floor(rnd() * 16)]).join('')); }
  xs.push(x); ys.push(y);
}
const inp = xs.map((x, i) => hex(x) + ' ' + hex(ys[i])).join('\n') + '\n';
const f = spawnSync('./v8pow.exe', [], { input: inp, encoding: 'utf8', maxBuffer: 1 << 28 }).stdout.split(String.fromCharCode(13)).join('').split(String.fromCharCode(10));
const r = spawnSync('./rpow.exe', [], { input: inp, encoding: 'utf8', maxBuffer: 1 << 28 }).stdout.split(String.fromCharCode(13)).join('').split(String.fromCharCode(10));
const nan = (h) => Number.isNaN(fromHex(h));
let df = 0, dr = 0, exf = null, exr = null;
xs.forEach((x, i) => { const n = hex(Math.pow(x, ys[i])); if (n !== f[i] && !(nan(n) && nan(f[i]))) { df++; exf = exf || [x, ys[i], n, f[i]]; } if (n !== r[i] && !(nan(n) && nan(r[i]))) { dr++; exr = exr || [x, ys[i], n, r[i]]; } });
console.log(JSON.stringify({ inputs: xs.length, node_vs_fdlibm_v8_136: df, ex_f: exf, node_vs_rust_powf: dr, ex_r: exr }));
