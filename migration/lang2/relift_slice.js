'use strict';
// RELIFT_SLICE: the old 185 real candidates (slice/lifted.json keeps each source text) lifted again with the lang2 lifter.
// Checks: every function the old lifter lifted gives the SAME object now; prints what changed for the 5 it could not lift.
// Usage: node relift_slice.js OUT.json
const fs = require('fs'); const path = require('path');
const L = require(path.join(__dirname, 'liftlib.js'));
const dec = (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v;
const enc = (k, v) => (typeof v === 'number' && !Number.isFinite(v)) ? { $num: String(v) } : v;
const rows = JSON.parse(fs.readFileSync(path.join(__dirname, '..', 'slice', 'lifted.json'), 'utf8'), dec);
const key = o => JSON.stringify(o, (k, v) => (typeof v === 'number') ? (Object.is(v, -0) ? '-0' : String(v)) : v);
let same = 0, diff = 0, newly = 0, stillCant = 0; const out = [];
rows.forEach((r, i) => {
  const o = { ...r };
  if (!r.src) { out.push(o); return; }
  const res = L.liftSource(r.src, r.sig, r.ret);
  if (r.obj) {
    if (res.obj && key(res.obj) === key(r.obj)) same++; else { diff++; console.log('DIFFERENT object for', i, r.name, res.cant || ''); }
  } else {
    if (res.obj) { newly++; o.obj = res.obj; delete o.cant; console.log('newly lifted', i, r.src.slice(0, 80)); }
    else { stillCant++; console.log("still can't", i, res.cant, '|', r.src.slice(0, 70).replace(/\n/g, ' ')); }
  }
  out.push(o);
});
fs.writeFileSync(process.argv[2] || 'slice_relifted.json', JSON.stringify(out, enc));
console.log('old lifted', same + diff, 'same object', same, 'different', diff, '| newly lifted', newly, "still can't", stillCant);
