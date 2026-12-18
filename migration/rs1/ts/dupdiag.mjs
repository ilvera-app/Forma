import { table, fileOf, makeLoader } from './common.mjs';
import { size } from './stmts.mjs';
import { freeVars } from './modpass.mjs';
const ld = makeLoader(null); const files = [...new Set(table.map(fileOf))];
for (const f of files) ld.load(f);
let tops = 0; const byShape = new Map();
for (const f of files) for (const s of ld.progs.get(f)) if (s[0] === 'fndecl' || (['const', 'let', 'var'].includes(s[0]) && s[2] && s[2][0] === 'fn')) {
  tops++; const fn = s[0] === 'fndecl' ? s[2] : s[2][1]; const nm = s[0] === 'fndecl' ? s[1] : s[1][1];
  const k = size(fn) + ':' + JSON.stringify(fn.params.length) ;
  if (!byShape.has(nm + ':' + size(fn))) byShape.set(nm + ':' + size(fn), []); byShape.get(nm + ':' + size(fn)).push(f.split('/').slice(-4).join('/') + ' free=' + [...freeVars(fn)].join(','));
}
console.log('top-level functions', tops, 'files', files.length);
for (const [k, v] of byShape) if (v.length > 1) console.log(k, v);
