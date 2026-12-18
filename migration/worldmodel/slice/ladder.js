'use strict';
// LADDER: which language feature to add next, by the data (greedy, most newly-supported functions first).
const all = require((process.env.FORMA_MIGRATION_ROOT + '/tsmeasure/cov_all.json'));
const tkind = t => (t === 'number' || t === 'boolean') ? null : 'type:' + t.replace(/<.*$/, '');
const need = all.map(x => {
  const s = new Set((x.flags || []));
  for (const t of x.sig) { const k = tkind(t); if (k) s.add(k); }
  const rk = tkind(x.ret); if (rk) s.add('ret:' + x.ret.replace(/<.*$/, ''));
  return s;
});
// the lifter today supports: numbers, booleans, + - * / %, comparisons, ?:, &&, ||, !, const, if/return.  Flags it tolerates:
let supported = new Set(['mod', 'div', 'floatlit']);
const N = all.length;
const cover = () => need.filter(s => [...s].every(f => supported.has(f))).length;
const steps = [['(today)', cover()]];
for (let step = 0; step < 14; step++) {
  let best = null, bestGain = -1;
  const cands = new Set(); for (const s of need) for (const f of s) if (!supported.has(f)) cands.add(f);
  const base = cover();
  for (const f of cands) { supported.add(f); const g = cover() - base; supported.delete(f); if (g > bestGain) { bestGain = g; best = f; } }
  if (!best || bestGain <= 0) {
    // no single feature helps: pick the one in most still-blocked functions
    const cnt = {}; for (const s of need) if (![...s].every(f => supported.has(f))) for (const f of s) if (!supported.has(f)) cnt[f] = (cnt[f] || 0) + 1;
    best = Object.entries(cnt).sort((a, b) => b[1] - a[1])[0][0];
  }
  supported.add(best); steps.push([best, cover()]);
}
console.log('functions', N);
let prev = 0;
for (const [f, c] of steps) { console.log(f.padEnd(22), String(c).padStart(5), (100 * c / N).toFixed(1) + '%', '+' + (c - prev)); prev = c; }
