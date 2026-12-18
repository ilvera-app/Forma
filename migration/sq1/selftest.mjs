// sq1/selftest.mjs: 1-step sequences from recorded cases. (1) JS runner must reproduce the recording; (2) Rust runner must agree with the e2e replay verdict.
import os from 'node:os'; try { os.setPriority(19); } catch { }
import { libMeta, runJs, toRustLine, runRust, AI } from './lib.mjs';
import { readFileSync, writeFileSync, readdirSync } from 'node:fs';
const libs = readdirSync(AI + '/sq1/snap/out'); const N = +(process.argv[2] || 25); const rep = {};
for (const lib of libs) {
  const meta = libMeta(lib); const mr = readFileSync(AI + '/sq1/snap/out/' + lib + '/MIGRATION_REPORT.md', 'utf8');
  const st = { jsSame: 0, jsDiff: 0, jsDiffEx: [], rust: {}, rustBadFns: {} };
  const lines = [], meta2 = [];
  for (const f of meta.fns) {
    const cs = (meta.byFn.get(f.key) || []).filter(c => !c.nd && !JSON.stringify(c.out).includes('$any')).slice(0, N);
    for (const c of cs) {
      const steps = [{ fn: f.key, args: c.in.map(w => ({ v: w })) }];
      const J = runJs(meta, steps, 'A'); const r = J.res[0];
      if (!r || r.hang) continue;
      const same = JSON.stringify(r.after) === JSON.stringify(c.after) && (c.out.$throw ? (r.out.$throw && r.out.$throw.name === c.out.$throw.name) : JSON.stringify(r.out) === JSON.stringify(c.out));
      if (same) st.jsSame++; else { st.jsDiff++; if (st.jsDiffEx.length < 3) st.jsDiffEx.push({ fn: f.key, in: JSON.stringify(c.in).slice(0, 120), rec: JSON.stringify(c.out).slice(0, 120), now: JSON.stringify(r.out).slice(0, 120) }); }
      // Rust: use the RECORDED want (as the e2e replay does)
      const t = toRustLine(lib, 'dyn', steps, [{ out: c.out, after: c.after }], 1);
      if (t.n === 1) { lines.push(t.line); meta2.push(f.key); }
    }
  }
  const rr = lines.length ? runRust(lines) : [];
  rr.forEach((x, i) => { st.rust[x.status] = (st.rust[x.status] || 0) + 1; if (x.status === 'diff') st.rustBadFns[meta2[i]] = (st.rustBadFns[meta2[i]] || 0) + 1; });
  // e2e verdict per function: translator replay clean?
  st.e2eNotClean = [...mr.matchAll(/^\| (\S+) \| \S+ \| [^|]+\| [^|]+\| ([^|]+)\|/gm)].filter(m => !/^clean/.test(m[2].trim())).map(m => m[1] + ':' + m[2].trim());
  rep[lib] = st; console.log(lib, JSON.stringify({ js: [st.jsSame, st.jsDiff], rust: st.rust, bad: st.rustBadFns, e2eNotClean: st.e2eNotClean }));
}
writeFileSync(AI + '/sq1/out/selftest.json', JSON.stringify(rep, null, 1));
