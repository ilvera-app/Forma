'use strict';
// R3: READ and REBUILD must not touch the lifted object or the function text (except handing row.src to original(), and choosing WHICH rows to run).
const fs = require('fs'); let bad = 0;
const allowed = [/original\(row\.src\)/, /filter\(r => r\.obj\)/];
for (const f of ['read.ts', 'rebuild.ts', 'tw/long2/enum_lib.ts', 'tw/long2/rank.ts', 'tw/core1_fix2/q45.ts', 'tw/edge1/edgegen.ts']) {
  fs.readFileSync(__dirname + '/' + f, 'utf8').split('\n').forEach((l, i) => {
    const code = l.replace(/\/\/.*$/, '');
    if (/\.obj\b|liftedToCore|lifted\.json|\br\.src\b|\brow\.src\b|\.lits\b/.test(code)) {
      const ok = allowed.some(a => a.test(code));
      console.log((ok ? 'allowed ' : 'HIT     ') + f + ':' + (i + 1) + ': ' + code.trim().slice(0, 100)); if (!ok) bad++;
    }
  });
}
console.log('R3 hits (not allowed):', bad);
process.exit(bad ? 1 : 0);
