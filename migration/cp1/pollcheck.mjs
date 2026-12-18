// cp1/pollcheck.mjs: re-run the recorded inputs of the given libs on the REAL functions with the prototype guard, report prototype pollution (cheap check, no re-recording)
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { PIN, reseed, protoCheckAndRestore } from './lib/pins.mjs';
import { makeRealLoader, callReal, AI } from '../lw1/ts/harness.mjs';
import { clone } from '../lw1/ts/inputs.mjs';
import { dec } from './lib/codec.mjs';
import { loadRecording } from './lib/replay.mjs';
for (const lib of process.argv.slice(2)) {
  const R = loadRecording(lib); const rl = makeRealLoader(); const found = {};
  for (const [fk, cases] of R.byFn) {
    const [file, name] = fk.split('::'); const f = rl.get(path.join(AI, 'rb1/repos', lib, 'package', file).replaceAll('\\', '/'), name); if (typeof f !== 'function') continue;
    let t = performance.now();
    for (const c of cases) { if (performance.now() - t > 15000) break; const a = clone(c.in.map(dec)); PIN.now = 1700000000000; PIN.seed = 123456789; reseed(); callReal(f, a); const pol = protoCheckAndRestore(); if (pol.length) (found[fk] ||= new Set()).add(pol.join(',')); }
  }
  console.log(lib, Object.keys(found).length ? JSON.stringify(Object.fromEntries(Object.entries(found).map(([k, v]) => [k, [...v].slice(0, 3)]))) : 'no pollution');
}
