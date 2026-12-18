// Export lifted LW1 terms of the 181 benchmark functions to JSON for the Python prover.
import { readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { liftSource } from '../../lw1/ts/lift.mjs';
const AI = path.resolve(path.dirname(new URL(import.meta.url).pathname.replace(/^\/([A-Za-z]:)/, '$1')), '..');
const table = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
const progs = {}; const funcs = [];
function findFn(prog, name) {
  const dot = name.split('.');
  for (const st of prog) {
    if (st[0] === 'fndecl' && st[1] === name) return st[2];
    if ((st[0] === 'const' || st[0] === 'let' || st[0] === 'var') && st[1][0] === 'pvar' && st[1][1] === name && st[2] && st[2][0] === 'fn') return st[2][1];
    if (st[0] === 'multi') { const r = findFn(st[1], name); if (r) return r; }
  }
  if (name === 'module.exports' || name === 'default') {
    for (const st of prog) {
      if (st[0] === 'export-default' && st[1][0] === 'fn') return st[1][1];
      if (st[0] === 'expr' && st[1][0] === 'assign' && st[1][2][0] === 'get' && st[1][2][1][1] === 'module' && st[1][3] && st[1][3][0] === 'fn') return st[1][3][1];
    }
  }
  if (dot.length === 2 && dot[0] === 'exports') {
    for (const st of prog) if (st[0] === 'expr' && st[1][0] === 'assign' && st[1][2][0] === 'get' && JSON.stringify(st[1][2][2]) === JSON.stringify(['str', dot[1]]) && st[1][3][0] === 'fn') return st[1][3][1];
  }
  return null;
}
for (const row of table) {
  const file = AI.split(String.fromCharCode(92)).join('/') + '/rb1/repos/' + row.lib + '/package/' + row.file;
  if (!progs[file]) { const text = readFileSync(file, 'utf8'); progs[file] = liftSource(text, file).prog; }
  const fn = findFn(progs[file], row.name);
  funcs.push({ lib: row.lib, file: row.file, abs: file, name: row.name, types: row.types, hasFn: !!fn, fn });
}
const progsOut = {}; for (const [f, p] of Object.entries(progs)) progsOut[f] = p;
writeFileSync('data/terms.json', JSON.stringify({ funcs, progs: progsOut }));
console.log(funcs.length, funcs.filter(f => f.hasFn).length, Object.keys(progs).length);
console.log(funcs.filter(f => !f.hasFn).map(f => f.lib + '/' + f.name).join('\n'));
