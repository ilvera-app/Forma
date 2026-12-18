// e2e/js/mktests.mjs <tdef.json>: write one Rust integration test per typed function, from recorded real-library cases
// (plain types only: num, str, bool). Expected values come from the REAL library recording.
import { readFileSync, writeFileSync } from 'node:fs';
import { loadRecording } from './replay.mjs';
const T = JSON.parse(readFileSync(process.argv[2], 'utf8')); const R = loadRecording(T.lib);
const hex = (x) => { const b = Buffer.alloc(8); b.writeDoubleBE(x); return '0x' + b.toString('hex') + 'u64'; };
const numOf = (w) => typeof w === 'number' ? w : (w && w.$n !== undefined ? (w.$n === 'NaN' ? NaN : w.$n === 'Infinity' ? Infinity : w.$n === '-Infinity' ? -Infinity : -0) : undefined);
const strOf = (w) => typeof w === 'string' ? w : (w && w.$s ? String.fromCharCode(...w.$s) : undefined);
const u16 = (s) => '[' + Array.from({ length: s.length }, (_, i) => s.charCodeAt(i) + 'u16').join(', ') + ']';
function lit(w, t) { if (t === 'num') { const v = numOf(w); return v === undefined ? null : `f64::from_bits(${hex(v)})`; } if (t === 'bool') return typeof w === 'boolean' ? String(w) : null; if (t === 'str') { const v = strOf(w); return v === undefined ? null : `&${u16(v)}`; } return null; }
let made = 0; const skipped = [];
for (const t of T.tests) {
  const plain = t.types.every(x => ['num', 'str', 'bool'].includes(x)) && ['num', 'str', 'bool'].includes(t.ret) && !t.throws;
  if (!plain) { skipped.push(t.fn + ' (types)'); continue; }
  const cases = (R.byFn.get(t.fn) || []).filter(c => c.out && 'ok' in c.out && !(c.nd && c.nd.length)); const seen = new Set(); const pick = [];
  for (const c of cases) { if (c.in.length !== t.types.length) continue; const k = JSON.stringify(c.out.ok); if (seen.has(k) && pick.length >= 3) continue; seen.add(k);
    const args = c.in.map((w, i) => lit(w, t.types[i])); const exp = lit(c.out.ok, t.ret === 'str' ? 'str' : t.ret); if (args.includes(null) || exp === null) continue; pick.push({ args, exp }); if (pick.length >= 8) break; }
  if (!pick.length) { skipped.push(t.fn + ' (no plain cases)'); continue; }
  let src = `// generated from recorded calls of the REAL JavaScript library (cp1 recording, locked)\n#![allow(clippy::approx_constant)]\nuse ${T.crate}::*;\n\n`;
  const rn = t.rust.split('::'); const path = rn.slice(0).join('::');
  src += `#[test]\nfn recorded_${t.rust.split('::').pop()}() {\n`;
  for (const p of pick) {
    const call = `${path}(${p.args.join(', ')})`;
    if (t.ret === 'num') src += `    let got = ${call};\n    let want = ${p.exp};\n    assert!(got.to_bits() == want.to_bits() || (got.is_nan() && want.is_nan()), "{:?} vs {:?}", got, want);\n`;
    else if (t.ret === 'bool') src += `    assert_eq!(${call}, ${p.exp});\n`;
    else src += `    assert_eq!(${call}, ${p.exp.slice(1)}.to_vec());\n`;
  }
  src += '}\n'; writeFileSync(T.outdir + t.file, src); made++;
}
console.log(`tests written ${made}, skipped ${skipped.length}`);
