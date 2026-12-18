'use strict';
// MUTATE_CALLS (lang2): break one Math call in a lifted function; the checkers must notice.
// Mutants per call site: swap with its partner (floor<->ceil, round<->trunc, min<->max, abs<->sign, sqrt->abs) and DROP the call (keep argument a; for min/max also keep b).
// Checker 1 = verify_cands.js (the propose-check-retry checker: original TypeScript in node vs the candidate object; 5,000 inputs + boundary combos).
// Checker 2 = print.js + run_diff.js (the mutant printed to C, Python, JS, TS against the original; every printer must show a mismatch).
// The unmutated objects go through the same checkers as a control (must pass).
// Usage: node mutate_calls.js LIFTED.json OUTDIR
const fs = require('fs'); const cp = require('child_process'); const path = require('path');
const [,, LIFTED, OUT] = process.argv;
fs.mkdirSync(OUT, { recursive: true });
const dec = (k, v) => (v && typeof v === 'object' && '$num' in v) ? Number(v.$num) : v;
const enc = (k, v) => (typeof v === 'number' && !Number.isFinite(v)) ? { $num: String(v) } : v;
const rows = JSON.parse(fs.readFileSync(LIFTED, 'utf8'), dec).filter(r => r.obj);
const clone = o => JSON.parse(JSON.stringify(o, enc), dec);
const SWAP = { floor: 'ceil', ceil: 'floor', round: 'trunc', trunc: 'round', min: 'max', max: 'min', abs: 'sign', sign: 'abs', sqrt: 'abs' };
function sites(t, out = []) { out.push(t); for (const k of ['a', 'b', 'c']) if (t[k] && typeof t[k] === 'object') sites(t[k], out); return out; }
const muts = [];
for (const r of rows) {
  const n = sites(r.obj.body).filter(t => t.k === 'call').length;
  for (let i = 0; i < n; i++) {
    const kinds = ['swap', 'drop_a']; if (sites(r.obj.body).filter(t => t.k === 'call')[i].b) kinds.push('drop_b');
    for (const kind of kinds) {
      const o = clone(r.obj); const s = sites(o.body).filter(t => t.k === 'call')[i];
      let what;
      if (kind === 'swap') { what = s.f + '->' + SWAP[s.f]; s.f = SWAP[s.f]; }
      else { const keep = kind === 'drop_a' ? s.a : s.b; what = 'drop Math.' + s.f + ' keep ' + (kind === 'drop_a' ? 'arg 1' : 'arg 2'); for (const k of Object.keys(s)) delete s[k]; Object.assign(s, keep); }
      muts.push({ name: r.name + ' #' + i + ' ' + what, src: r.src, obj: o, base: r.name, kind });
    }
  }
}
// checker 1
const vcIn = rows.map(r => ({ src: r.src, ptypes: r.obj.ptypes, nums: [], cands: [r.obj.body, ...muts.filter(m => m.base === r.name).map(m => m.obj.body)] }));
fs.writeFileSync(path.join(OUT, 'vc_in.json'), JSON.stringify(vcIn, enc));
cp.execSync(`node "${path.join(__dirname, 'verify_cands.js')}" "${OUT}/vc_in.json" "${OUT}/vc_out.json" 5000 424242 20000`, { stdio: 'inherit' });
const flags = JSON.parse(fs.readFileSync(path.join(OUT, 'vc_out.json'), 'utf8'));
let ctrlFail = 0; const surv1 = [];
rows.forEach((r, i) => { if (flags[i][0] !== true) { ctrlFail++; console.log('CONTROL FAILED (unmutated rejected):', r.name); } });
let k = 0;
rows.forEach((r, i) => { const ms = muts.filter(m => m.base === r.name); ms.forEach((m, j) => { if (flags[i][j + 1] !== false) surv1.push(m.name); }); });
console.log('checker 1 (verify_cands): functions', rows.length, 'with calls', new Set(muts.map(m => m.base)).size, '| mutants', muts.length, 'caught', muts.length - surv1.length, 'survived', surv1.length, '| unmutated rejected', ctrlFail);
const byKind = {}; for (const m of muts) { const key = m.kind === 'swap' ? m.name.split(' ').pop() : m.kind; byKind[key] = byKind[key] || [0, 0]; byKind[key][0]++; if (!surv1.includes(m.name)) byKind[key][1]++; }
console.log('   caught by kind:', Object.entries(byKind).map(([q, [a, b]]) => `${q} ${b}/${a}`).join(', '));
for (const s of surv1) console.log('   SURVIVED checker 1:', s);
// checker 2: every mutant printed into every language
fs.writeFileSync(path.join(OUT, 'mutants.json'), JSON.stringify(muts.map(m => ({ name: m.name, src: m.src, obj: m.obj })), enc));
cp.execSync(`node "${path.join(__dirname, 'print.js')}" "${OUT}/mutants.json" "${OUT}"`);
const txt = cp.execSync(`node "${path.join(__dirname, 'run_diff.js')}" "${OUT}/mutants.json" "${OUT}" 2000`, { env: { ...process.env, PERFN: '1' }, maxBuffer: 1 << 28 }).toString();
const langs = {}; let cur = null;
for (const line of txt.split('\n')) {
  const m = line.match(/^(C|Python|JS|TS)\s+mismatches (\d+)/); if (m) { cur = m[1]; langs[cur] = new Set(); continue; }
  const b = line.match(/^\s+by function: (.*)$/); if (b && cur) for (const part of b[1].split(/ (?=\S+ #\d+ )/)) langs[cur].add(part.replace(/=\d+$/, ''));
}
for (const L of ['C', 'Python', 'JS', 'TS']) {
  const caught = muts.filter(m => langs[L] && langs[L].has(m.name)).length;
  console.log(`checker 2 (${L} printed mutant vs original): caught ${caught} of ${muts.length}` + (caught < muts.length ? ' | survived: ' + muts.filter(m => !(langs[L] && langs[L].has(m.name))).map(m => m.name).join('; ') : ''));
}
