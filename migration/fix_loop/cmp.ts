// combo1/cmp.ts: quick compare of result files. usage: node cmp.ts <file1> <file2> ...   (prints built/right/wrong/ms and the names built)
import { readFileSync } from 'node:fs';
for (const f of process.argv.slice(2)) {
  const r = readFileSync(f, 'utf8').split('\n').filter(l => l.trim()).map(l => JSON.parse(l)); const b = r.filter(x => x.built);
  console.log(f.split('/').pop(), 'n', r.length, 'built', b.length, 'right', b.filter(x => x.right).length, 'WRONG', b.filter(x => !x.right).length, 'ms', Math.round(r.reduce((s, x) => s + x.ms, 0) / r.length), 'checks', Math.round(r.reduce((s, x) => s + x.checks, 0) / r.length), 'libSolved', r.reduce((s, x) => s + (x.libSolved ?? 0), 0), 'bankSolved', r.reduce((s, x) => s + (x.bankSolved ?? 0), 0));
  console.log('  built:', b.map(x => x.name.replace(/^b\d_/, '') + '(' + x.size + ')').join(' '));
  console.log('  cant:', Object.entries(r.filter(x => !x.built).reduce((m: any, x) => (m[x.cant] = (m[x.cant] ?? 0) + 1, m), {})).map(([k, v]) => k + ' ' + v).join(', '));
}
