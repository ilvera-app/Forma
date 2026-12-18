'use strict';
const fs = require('fs');
const repos = ['date-fns', 'ky', 'swr', 'trpc', 'zod'];
const all = [];
for (const r of repos) {
  const d = JSON.parse(fs.readFileSync(`../cov_${r}.json`, 'utf8'))[r];
  for (const f of d.funcs) all.push({ repo: r, ...f });
}
// signature kinds become flags too
const sigFlag = k => {
  k = k.replace(/^rest:/, '');
  if (k === 'number' || k === 'boolean' || k === 'nullish') return null;
  if (k === 'string') return 'string';
  if (k === 'dynamic') return 'dynamic';
  if (k === 'function') return 'funcvalue';
  if (k === 'bigint') return 'bigint';
  if (k.startsWith('array<')) { const e = k.slice(6, -1); return (e === 'number' || e === 'boolean') ? 'array' : 'array+' + (e === 'string' ? 'string' : 'object'); }
  return 'object';
};
for (const f of all) {
  const fl = new Set(f.flags);
  for (const k of f.sig) { const x = sigFlag(k); if (x) { if (x.startsWith('array+')) { fl.add('array'); fl.add(x.slice(6)); } else fl.add(x); } }
  const rf = sigFlag(f.ret); if (rf) { if (rf.startsWith('array+')) { fl.add('array'); fl.add(rf.slice(6)); } else fl.add(rf); }
  f.F = fl;
}
const total = all.length;
const pct = (n, d = total) => (100 * n / d).toFixed(1) + '%';
console.log(`functions: ${total}, files: ${repos.map(r => r).join(',')}`);
const lines = all.map(f => f.lines).sort((a, b) => a - b);
console.log(`lines per function: median ${lines[Math.floor(total / 2)]}, p90 ${lines[Math.floor(total * 0.9)]}, max ${lines[total - 1]}, total ${lines.reduce((a, b) => a + b, 0)}`);
console.log(`chars total ${all.reduce((a, f) => a + f.chars, 0)} (about ${Math.round(all.reduce((a, f) => a + f.chars, 0) / 4)} tokens)`);

const freq = {};
for (const f of all) for (const x of f.F) freq[x] = (freq[x] || 0) + 1;
console.log('\nFEATURE FREQUENCY (share of functions using it)');
for (const [k, v] of Object.entries(freq).sort((a, b) => b[1] - a[1])) console.log(`  ${k.padEnd(12)} ${String(v).padStart(5)}  ${pct(v)}`);

const none = all.filter(f => f.F.size === 0);
console.log(`\nfunctions using NONE of these features (pure numbers/booleans, ifs, locals): ${none.length} (${pct(none.length)})`);

// greedy coverage
const feats = Object.keys(freq);
let allowed = new Set();
console.log('\nGREEDY: add one feature at a time, always the one that makes the most functions expressible');
console.log('step  feature        covered   cumulative');
let covered = all.filter(f => [...f.F].every(x => allowed.has(x))).length;
console.log(`0     (nothing)      ${String(covered).padStart(6)}   ${pct(covered)}`);
const order = [];
for (let step = 1; step <= feats.length; step++) {
  let best = null, bestC = -1;
  for (const x of feats) {
    if (allowed.has(x)) continue;
    const a = new Set(allowed); a.add(x);
    const c = all.filter(f => [...f.F].every(y => a.has(y))).length;
    if (c > bestC || (c === bestC && freq[x] > freq[best])) { best = x; bestC = c; }
  }
  if (!best) break;
  allowed.add(best); order.push(best);
  console.log(`${String(step).padEnd(5)} ${best.padEnd(14)} ${String(bestC).padStart(6)}   ${pct(bestC)}`);
  if (bestC === total) break;
}
// per repo at a few cut points
console.log('\nPER REPO coverage when the first N greedy features are supported');
for (const N of [0, 3, 6, 10, 15]) {
  const a = new Set(order.slice(0, N));
  const row = repos.map(r => { const fs_ = all.filter(f => f.repo === r); const c = fs_.filter(f => [...f.F].every(x => a.has(x))).length; return `${r}:${pct(c, fs_.length)}`; });
  console.log(`  N=${N} [${order.slice(0, N).join(',')}]  ${row.join('  ')}`);
}
// "pure scalar" strict tier: numbers/booleans only
console.log('\nSAMPLE of functions needing no feature at all (check by hand):');
const rnd = (s => () => (s = (s * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff)(7);
const pick = [...none].sort(() => rnd() - 0.5).slice(0, 12);
for (const f of pick) console.log(`  ${f.repo}/${f.file}:${f.start} ${f.name} (${f.lines} lines) sig=${f.sig.join(',')} ret=${f.ret}`);
fs.writeFileSync('../cov_all.json', JSON.stringify(all.map(f => ({ ...f, F: [...f.F] }))));
