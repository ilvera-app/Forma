// PR5 check A1-A3: node results for charAt(k), slice(k), fromCharCode(x), fromCharCode.apply(null, list).  usage: node gen_a.mjs N > cases_a.json
const N = Number(process.argv[2] || 20000); let seed = 12345; const r = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const units = [0, 1, 48, 55, 65, 97, 120, 0x7f, 0xff, 0x100, 0xd7ff, 0xd800, 0xdbff, 0xdc00, 0xdfff, 0xe000, 0xfffe, 0xffff];
const str = () => { const n = Math.floor(r() * 9); let s = ''; for (let i = 0; i < n; i++) s += String.fromCharCode(r() < 0.5 ? units[Math.floor(r() * units.length)] : Math.floor(r() * 65536)); return s; };
const nums = [0, -0, 1, -1, 0.5, -0.5, 65535, 65536, 65537, -65536, 4294967295, 4294967296, 4294967297, -4294967297, 2 ** 31, -(2 ** 31), 2 ** 53, 2 ** 53 + 2, 2 ** 84, 2 ** 84 + 2 ** 33, 1e300, -1e300, NaN, Infinity, -Infinity, 5e-324, 0x10ffff, 0xd7c0 + (0x10ffff >> 10), 1.9999999999];
const num = () => r() < 0.4 ? nums[Math.floor(r() * nums.length)] : r() < 0.5 ? Math.floor((r() - 0.5) * 2 ** (1 + Math.floor(r() * 60))) : (r() - 0.5) * 10 ** Math.floor(r() * 40 - 10);
const hex = (x) => { const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const u = (s) => [...Array(s.length).keys()].map(i => s.charCodeAt(i));
const out = [];
for (let i = 0; i < N; i++) {
  const s = str(), k = Math.floor(r() * 11); out.push({ op: 'charAt', s: u(s), k, out: u(s.charAt(k)) }); out.push({ op: 'slice', s: u(s), k, out: u(s.slice(k)) });
  const x = num(); out.push({ op: 'fcc', x: hex(x), out: u(String.fromCharCode(x)) });
  const l = Array.from({ length: 1 + Math.floor(r() * 3) }, num); const ap = String.fromCharCode.apply(null, l); const cat = l.map(y => String.fromCharCode(y)).join(''); out.push({ op: 'apply', xs: l.map(hex), out: u(ap), same: ap === cat });
}
console.log(JSON.stringify(out));
