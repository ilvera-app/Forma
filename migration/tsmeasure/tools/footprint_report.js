'use strict';
const fs = require('fs');
const R = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const pct = (a, b) => (b ? (100 * a / b).toFixed(1) + '%' : '-');
const add = (A, B) => { const o = {}; for (const k of new Set([...Object.keys(A), ...Object.keys(B)])) o[k] = typeof A[k] === 'object' || typeof B[k] === 'object' ? addSubs(A[k] || {}, B[k] || {}) : (A[k] || 0) + (B[k] || 0); return o; };
const addSubs = (a, b) => { const o = { ...a }; for (const [k, v] of Object.entries(b)) o[k] = (o[k] || 0) + v; return o; };

function row(label, C) {
  const p = C.pairs;
  if (process.argv[3] === 'bw') {
    const b = C.blocks;
    return `${label.padEnd(10)} blocks ${String(b).padStart(6)} | block-averaged:  indep ${pct(C.bwIndependent, b).padStart(6)}  barrier ${pct(C.bwBarrier, b).padStart(6)}  dataflow ${pct(C.bwDataflow, b).padStart(6)}  shared ${pct(C.bwShared, b).padStart(6)}  opaque ${pct(C.bwOpaque, b).padStart(6)}`;
  }
  return `${label.padEnd(10)} blocks ${String(C.blocks).padStart(6)}  stmts ${String(C.stmts).padStart(7)}  pairs ${String(p).padStart(8)} | ` +
    `indep ${pct(C.independent, p).padStart(6)}  barrier ${pct(C.barrier, p).padStart(6)}  dataflow ${pct(C.dataflow, p).padStart(6)}  ` +
    `shared ${pct(C.shared, p).padStart(6)} (comm-sure ${pct(C.commSure, p).padStart(5)}, maybe ${pct(C.commMaybe, p).padStart(5)})  opaque ${pct(C.opaque, p).padStart(6)} | ` +
    `parallelism: with rule ${(C.stmts / C.critAll).toFixed(2)}x, inherent only ${(C.stmts / C.critInh).toFixed(2)}x`;
}
const names = Object.keys(R);
for (const part of ['fnBody', 'nested']) {
  console.log(`\n=== statements inside ${part === 'fnBody' ? 'function bodies' : 'nested blocks (if/loop/try bodies)'} ===`);
  for (const mode of ['OPT', 'MID', 'PES']) {
    console.log(`-- ${mode}`);
    let tot = null;
    for (const n of names) { console.log(row(n, R[n][part][mode])); tot = tot ? add(tot, R[n][part][mode]) : R[n][part][mode]; }
    console.log(row('ALL', tot));
  }
}
function crow(label, C) {
  const p = C.pairs;
  return `${label.padEnd(10)} units ${String(C.units).padStart(6)} pairs ${String(p).padStart(8)} | independent ${pct(C.independent, p).padStart(6)}  shared ${pct(C.shared, p).padStart(6)} (comm-sure ${pct(C.commSure, p)})  opaque ${pct(C.opaque, p).padStart(6)}  subs ${JSON.stringify(C.subs)}`;
}
for (const part of ['methods', 'topFns']) {
  console.log(`\n=== ${part === 'methods' ? 'sibling METHODS of one class' : 'sibling top-level FUNCTIONS of one file'} ===`);
  for (const mode of ['OPT', 'MID', 'PES']) {
    console.log(`-- ${mode}`);
    let tot = null;
    for (const n of names) { console.log(crow(n, R[n][part][mode])); tot = tot ? add(tot, R[n][part][mode]) : R[n][part][mode]; }
    console.log(crow('ALL', tot));
  }
}
let vias = {}, on = {};
for (const n of names) { vias = addSubs(vias, R[n].vias); on = addSubs(on, R[n].opaqueNames); }
const top = (o, k) => Object.entries(o).sort((a, b) => b[1] - a[1]).slice(0, k).map(([a, b]) => `${a}:${b}`).join('  ');
console.log('\nmutator names behind OPT shared pairs (function bodies):', top(vias, 12));
console.log('callee names behind opaque statements:', top(on, 25));

{
  let c = {}, cb = {}, nb = 0;
  for (const n of names) { c = addSubs(c, R[n].causes || {}); cb = addSubs(cb, R[n].causesBlk || {}); }
  const tot = Object.values(c).reduce((a, b) => a + b, 0);
  const totb = Object.values(cb).reduce((a, b) => a + b, 0);
  console.log('\nWHAT CAUSES the MID conflicts between statements in function bodies (share of conflicting pairs; block-averaged in brackets):');
  for (const [k, v] of Object.entries(c).sort((a, b) => b[1] - a[1])) console.log('  ' + k.padEnd(48) + pct(v, tot).padStart(7) + '   [' + pct(cb[k] || 0, totb) + ']');
}
