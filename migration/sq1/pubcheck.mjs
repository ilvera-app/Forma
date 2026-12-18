import { makeRealLoader } from '../lw1/ts/harness.mjs';
import { libMeta } from './lib.mjs';
import { readdirSync, writeFileSync } from 'node:fs';
const out = {};
for (const lib of readdirSync((process.env.FORMA_MIGRATION_ROOT + '/sq1/snap/out'))) {
  const meta = libMeta(lib); const L = makeRealLoader(); out[lib] = [];
  for (const f of meta.fns) {
    let pub = f.pub;
    try { const m = L.load(f.file); const e = m.modObj.exports; const fn = L.get(f.file, f.name);
      if (typeof fn === 'function' && (e === fn || (e && typeof e === 'object' && Object.values(e).includes(fn)) || (e && typeof e === 'function' && Object.values(e).includes(fn)))) pub = true; } catch (e) { }
    if (pub) out[lib].push(f.key);
  }
  console.log(lib, out[lib].join(' '));
}
writeFileSync((process.env.FORMA_MIGRATION_ROOT + '/sq1/out/public.json'), JSON.stringify(out, null, 1));
