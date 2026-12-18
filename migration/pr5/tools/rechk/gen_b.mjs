// PR5 check A5: node codePointAt.  usage: node gen_b.mjs N > cases_b.json
const N = Number(process.argv[2] || 20000); let seed = 777; const r = () => (seed = (seed * 1103515245 + 12345) % 2147483648) / 2147483648;
const units = [0, 1, 67, 99, 0xd7ff, 0xd800, 0xd801, 0xdbff, 0xdc00, 0xdc01, 0xdfff, 0xe000, 0xffff];
const str = () => { const n = Math.floor(r() * 6); let s = ''; for (let i = 0; i < n; i++) s += String.fromCharCode(r() < 0.7 ? units[Math.floor(r() * units.length)] : Math.floor(r() * 65536)); return s; };
const poss = [0, 1, 2, 3, 4, 5, 6, -1, -0, 0.5, 1.7, -0.5, NaN, Infinity, -Infinity, 2 ** 32, 1e300];
const hex = (x) => { const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const out = [];
for (let i = 0; i < N; i++) { const s = str(); const p = poss[Math.floor(r() * poss.length)]; const v = s.codePointAt(p); out.push({ s: [...Array(s.length).keys()].map(i => s.charCodeAt(i)), p: hex(p), k: Number.isInteger(p) && p >= 0 && !Object.is(p, -0) && p < 2 ** 31 ? p : null, out: v === undefined ? null : v }); }
console.log(JSON.stringify(out));
