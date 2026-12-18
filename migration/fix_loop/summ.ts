// combo1/summ.ts: summary table for a grid (or any list of configs) + INTERACTIONS.
// usage: node summ.ts <grid name | grid file | c1,c2,..> [tag=""]
// Table: per config and bucket: built / n, WRONG, can't by reason, mean checks, mean ms (the standard row). "right" = built and equal to hidden (scale1 judge).
// Interactions (needs configs with "flags", e.g. from mkfactorial.ts): for every ordered pair of parts (X, Y): effect of X on built% when Y is off, when Y is on,
//   and the difference (interaction), averaged over the other parts; per bucket and pooled. One cell = 40 programs, 1 program = 2.5 points, noise about +-3 programs
//   (scale1), so differences below 5 points are NOT called real here ("within noise").
import { readFileSync, existsSync } from 'node:fs';
const H = 'C:/Users/ilver/Desktop/AI/toyworld/combo1/';
const [g, tag = ''] = process.argv.slice(2);
const rl = (f: string) => readFileSync(f, 'utf8').split('\n').map(s => s.trim()).filter(Boolean);
const cfgs = existsSync(g) ? rl(g) : existsSync(H + 'grids/' + g + '.txt') ? rl(H + 'grids/' + g + '.txt') : g.split(',');
const BENCH = [['b1', '3-11'], ['b2', '12-25'], ['b3', '26-40'], ['b4', '41-60']];
type Cell = { n: number; built: number; right: number; wrong: number; cant: { [k: string]: number }; checks: number; ms: number };
const cell = (c: string, b: string): Cell | null => {
  const f = `${H}results/${c}${tag}_${b}_0.jsonl`; if (!existsSync(f)) return null;
  const rows = readFileSync(f, 'utf8').split('\n').filter(l => l.trim()).map(l => JSON.parse(l)); if (!rows.length) return null;
  const built = rows.filter(r => r.built), cant: { [k: string]: number } = {};
  for (const r of rows.filter(r => !r.built)) { const k = (r.cant ?? '?').replace('out of ', 'o/').replace('no legal move', 'nomove').slice(0, 14); cant[k] = (cant[k] ?? 0) + 1; }
  return { n: rows.length, built: built.length, right: built.filter(r => r.right).length, wrong: built.filter(r => !r.right).length, cant, checks: rows.reduce((s, r) => s + r.checks, 0) / rows.length, ms: rows.reduce((s, r) => s + r.ms, 0) / rows.length };
};
const out: string[] = [];
out.push('| config | bucket | built | right | WRONG | cant (by reason) | checks | ms |'); out.push('|---|---|---|---|---|---|---|---|');
const data = new Map<string, Map<string, Cell>>();
for (const c of cfgs) {
  const m = new Map<string, Cell>(); data.set(c, m);
  for (const [b, bn] of BENCH) {
    const x = cell(c, b); if (!x) continue; m.set(b, x);
    out.push(`| ${c} | ${bn} | ${x.built}/${x.n} (${(100 * x.built / x.n).toFixed(0)}%) | ${x.right} | ${x.wrong} | ${Object.entries(x.cant).map(([k, v]) => k + ' ' + v).join(', ')} | ${x.checks.toFixed(0)} | ${x.ms.toFixed(0)} |`);
  }
}
console.log(out.join('\n'));
// ---- interactions ----
const flags = (c: string) => { try { return JSON.parse(readFileSync(`${H}configs/${c}.json`, 'utf8')).flags as { [k: string]: number } | undefined; } catch { return undefined; } };
const fl = new Map<string, { [k: string]: number }>(); for (const c of cfgs) { const f = flags(c); if (f) fl.set(c, f); }
if (fl.size >= 4) {
  const parts = Object.keys([...fl.values()][0]);
  const pct = (c: string, bs: string[]) => { let n = 0, b = 0; for (const k of bs) { const x = data.get(c)?.get(k); if (x) { n += x.n; b += x.built; } } return n ? 100 * b / n : NaN; };
  const eff = (X: string, bs: string[], Y?: string, yv?: number): number => {   // mean over configs with X=0 of (built(X=1) - built(X=0)), other parts equal; restricted to Y=yv
    const ds: number[] = [];
    for (const [c, f] of fl) {
      if (f[X] !== 0) continue; if (Y && f[Y] !== yv) continue;
      const twin = [...fl].find(([, f2]) => f2[X] === 1 && parts.every(p => p === X || f2[p] === f[p])); if (!twin) continue;
      const a = pct(c, bs), b = pct(twin[0], bs); if (!isNaN(a) && !isNaN(b)) ds.push(b - a);
    }
    return ds.length ? ds.reduce((s, v) => s + v, 0) / ds.length : NaN;
  };
  const f1 = (x: number) => isNaN(x) ? 'n/a' : (x >= 0 ? '+' : '') + x.toFixed(1);
  console.log('\nMAIN EFFECT of each part on built% (points; mean over all other settings), per bucket and pooled');
  console.log('| part | ' + BENCH.map(b => b[1]).join(' | ') + ' | pooled |'); console.log('|---|' + BENCH.map(() => '---').join('|') + '|---|');
  for (const X of parts) console.log(`| ${X} | ${BENCH.map(([b]) => f1(eff(X, [b]))).join(' | ')} | ${f1(eff(X, BENCH.map(b => b[0])))} |`);
  console.log('\nINTERACTIONS (pooled over buckets): effect of X when Y is off / on, and difference. |diff| < 5 points = within noise.');
  console.log('| X | Y | X effect, Y off | X effect, Y on | diff | reading |'); console.log('|---|---|---|---|---|---|');
  const all = BENCH.map(b => b[0]);
  for (const X of parts) for (const Y of parts) {
    if (X === Y) continue; const a = eff(X, all, Y, 0), b = eff(X, all, Y, 1), d = b - a;
    const rd = isNaN(d) ? 'n/a' : Math.abs(d) < 5 ? 'within noise' : d > 0 ? `${X} helps more when ${Y} is on` : `${X} helps more when ${Y} is off`;
    console.log(`| ${X} | ${Y} | ${f1(a)} | ${f1(b)} | ${f1(d)} | ${rd} |`);
  }
}
