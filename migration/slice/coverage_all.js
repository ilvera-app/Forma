'use strict';
// Q4: for EVERY function of the 5 repos: lifted, or "can't" with a reason.  Nothing is silently skipped.
const all = require((process.env.FORMA_MIGRATION_ROOT + '/tsmeasure/cov_all.json'));
const lifted = JSON.parse(require('fs').readFileSync('lifted.json', 'utf8'));
const liftedKey = new Set(lifted.filter(r => r.obj).map(r => [r.repo, r.file, r.name, r.start].join('|')));
const okf = new Set(['mod', 'div', 'floatlit']);
const isNB = t => t === 'number' || t === 'boolean';
const reasons = {}; let n = 0, ok = 0, unreported = 0;
const rows = [];
for (const x of all) {
  n++;
  const key = [x.repo, x.file, x.name, x.start].join('|');
  if (liftedKey.has(key)) { ok++; rows.push({ key, status: 'lifted' }); continue; }
  const why = [];
  for (const t of x.sig) if (!isNB(t)) why.push('param:' + t.replace(/<.*$/, ''));
  if (!isNB(x.ret)) why.push('ret:' + x.ret.replace(/<.*$/, ''));
  for (const f of (x.flags || [])) if (!okf.has(f)) why.push(f);
  if (x.sig.length === 0) why.push('no-params');
  if (why.length === 0) why.push('lifter-refused (typed lifting: ' + (lifted.find(r => [r.repo, r.file, r.name, r.start].join('|') === key) || {}).cant + ')');
  const first = why[0];
  reasons[first] = (reasons[first] || 0) + 1;
  rows.push({ key, status: "can't", why });
  if (!why.length) unreported++;
}
console.log('functions', n, 'lifted', ok, `(${(100 * ok / n).toFixed(2)}%)`, "can't", n - ok, 'without a reason', unreported);
const top = Object.entries(reasons).sort((a, b) => b[1] - a[1]).slice(0, 12);
console.log('first blocking reason, top 12:'); for (const [r, c] of top) console.log(' ', r.padEnd(24), c);
require('fs').writeFileSync('coverage_all.json', JSON.stringify(rows));
