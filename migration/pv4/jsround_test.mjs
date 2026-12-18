// checks the floating-point form used for Math.round in sem.js_round against the real Math.round (node), 2e6 inputs incl. edge cases
const spec = (x) => { if (Number.isNaN(x) || !Number.isFinite(x) || x === 0) return x; if (Math.abs(x) >= 4503599627370496) return x; const f = Math.floor(x); const r = (x - f) >= 0.5 ? f + 1 : f; return (r === 0 && x < 0) ? -0 : r; };
const buf = new DataView(new ArrayBuffer(8)); let bad = 0, n = 0;
const edge = [0.5, -0.5, 0.49999999999999994, -0.49999999999999994, 1.5, -1.5, 2.5, -2.5, 4503599627370495.5, -4503599627370495.5, 4503599627370496, 4503599627370497, -4503599627370496, 0, -0, 1e300, -1e300, 5e-324, -5e-324, 0.1, -0.1, 1 - 2 ** -53, 2 ** 52 - 0.5, -(2 ** 52) + 0.5];
for (const x of edge) { n++; if (!Object.is(spec(x), Math.round(x))) { bad++; console.log('BAD', x, spec(x), Math.round(x)); } }
let s = 12345n;
for (let i = 0; i < 2000000; i++) {
  s = (s * 6364136223846793005n + 1442695040888963407n) & 0xFFFFFFFFFFFFFFFFn;
  let x;
  if (i % 3 === 0) { buf.setBigUint64(0, s); x = buf.getFloat64(0); }
  else if (i % 3 === 1) x = (Number(s % 2000001n) - 1000000) / 2 + (i % 7 === 0 ? 2 ** -53 : 0);
  else x = (Number(s % 200000001n) - 100000000) / 1000 ;
  n++; if (!Object.is(spec(x), Math.round(x))) { bad++; if (bad < 10) console.log('BAD', x, spec(x), Math.round(x)); }
}
console.log('js_round form vs node Math.round: inputs', n, 'mismatches', bad);
