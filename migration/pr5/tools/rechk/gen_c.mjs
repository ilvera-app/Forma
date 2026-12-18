// PR5 check A13: node Number.prototype.toFixed.  usage: node gen_c.mjs N > cases_c.json
const N = Number(process.argv[2] || 20000); let seed = 4242; const r = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const hex = (x) => { const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const fromHex = (h) => { const b = new DataView(new ArrayBuffer(8)); b.setBigUint64(0, BigInt('0x' + h)); return b.getFloat64(0); };
const special = [0, -0, 0.5, 1.5, 2.5, -2.5, 1.005, 1.045, 0.125, 0.375, 1e-7, 1.5e-7, 123.456, 1e20, 9.99e20, 1e21, -1e21, 1e22, 5e-324, -5e-324, 2.2250738585072014e-308, 1.7976931348623157e308, NaN, Infinity, -Infinity, 0.000001, 4.35, 1.45, 8.345, 10.235, 2 ** 53, 2 ** 53 + 2, 2 ** 69, 2 ** 70 - 2 ** 18];
const fds = [0, 1, 2, 3, 5, 10, 20, 50, 99, 100, -1, 101, NaN, Infinity, -Infinity, 1.5, 99.9, 100.5, -0.5, -0];
const out = [];
for (let i = 0; i < N; i++) {
  let x; const u = r();
  if (u < 0.15) x = special[Math.floor(r() * special.length)];
  else if (u < 0.3) { const h = Array.from({ length: 16 }, () => '0123456789abcdef'[Math.floor(r() * 16)]).join(''); x = fromHex(h); }
  else if (u < 0.6) x = Math.round((r() - 0.5) * 10 ** Math.floor(r() * 8)) / 10 ** Math.floor(r() * 6) + (r() < 0.3 ? 0.5 / 10 ** Math.floor(r() * 4) : 0);
  else x = (r() - 0.5) * 10 ** Math.floor(r() * 50 - 25);
  const f = r() < 0.2 ? fds[Math.floor(r() * fds.length)] : Math.floor(r() * 101);
  let o; try { const v = x.toFixed(f); o = 'V' + [...v].map(c => c.charCodeAt(0)).join(','); } catch (e) { o = 'E' + e.constructor.name + ' ' + e.message; }
  out.push(hex(x) + ' ' + (Number.isNaN(f) ? '7ff8000000000000' : hex(f)) + ' ' + o);
}
console.log(out.join('\n'));
