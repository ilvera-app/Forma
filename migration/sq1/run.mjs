// sq1/run.mjs [nPerLib] [libFilter] [mode]   mode: pub (public functions, default) | proven (PROVEN functions only, dyn AND typed forms)
// Kind (a): Rust crate vs JS original, every step. Writes out/run_<mode>.json
import os from 'node:os'; try { os.setPriority(19); } catch { }
import { dec } from '../cp1/lib/codec.mjs';
import { kindOf, libMeta, pools, rng, buildSeq, runJsStable, toRustLine, runRust, shrink, AI } from './lib.mjs';
import { readFileSync, writeFileSync, readdirSync, existsSync } from 'node:fs';
const N = +(process.argv[2] || 200); const only = process.argv[3] && process.argv[3] !== 'all' ? process.argv[3] : null; const mode = process.argv[4] || 'pub';
const TAB = JSON.parse(readFileSync(AI + '/sq1/out_table.json', 'utf8'));
const rustKeys = new Set(); for (const l of readFileSync(AI + '/sq1/rust/src/table.rs', 'utf8').matchAll(/\("([^"]+)", "([^"]+)", "(dyn|typed)"/g)) rustKeys.add(l[1] + '|' + l[2] + '|' + l[3]);
const libs = readdirSync(AI + '/sq1/snap/out').filter(l => !only || l === only);
const all = { mode, N, libs: {} };
for (const lib of libs) {
  const t0 = performance.now(); const meta = libMeta(lib);
  const mr = readFileSync(AI + '/sq1/snap/out/' + lib + '/MIGRATION_REPORT.md', 'utf8');
  const notClean = new Set([...mr.matchAll(/^\| (\S+) \| \S+ \| [^|]+\| [^|]+\| ([^|]+)\|/gm)].filter(m => !/^clean/.test(m[2].trim())).map(m => m[1]));
  let keys;
  if (mode === 'proven' || mode === 'proventyped') { const pv = new Set((TAB.libs[lib] || {}).proven || []); keys = meta.fns.filter(f => pv.has(f.name) && rustKeys.has(lib + '|' + f.key + '|dyn')).map(f => f.key); }
  else keys = meta.fns.filter(f => f.pub && rustKeys.has(lib + '|' + f.key + '|dyn')).map(f => f.key);
  const st = { keys, seqs: 0, compared: 0, stepsCompared: 0, refArgs: 0, litArgs: 0, why: {}, rust: {}, diffs: [], sigs: {} };
  if (!keys.length) { all.libs[lib] = st; console.log(lib, 'no Rust functions'); continue; }
  const P = pools(meta, keys);
  if (mode === 'proventyped') {   // keep only recorded inputs the typed form accepts (1-step check with the recorded answer)
    for (const k of keys) {
      const keep = c => { const t = toRustLine(lib, 'typed', [{ fn: k, args: c.in.map(w => ({ v: w })) }], [{ out: c.out, after: c.after }], 1); if (t.n < 1) return false; const r = runRust([t.line])[0]; return r.status === 'same' || r.status === 'diff'; };
      const all = P[k].all.slice(0, 150).filter(keep); P[k].all = all; P[k].good = all.filter(c => !c.out.$throw);
      const pk = []; for (const c of all) c.in.forEach((w, i) => { (pk[i] = pk[i] || new Set()).add(kindOf(dec(w))); }); P[k].posKinds = pk;
    }
    keys = keys.filter(k => rustKeys.has(lib + '|' + k + '|typed'));
  }
  keys = keys.filter(k => P[k].all.length); st.keys = keys;
  const R = rng(0x5eed + lib.length * 7919 + lib.charCodeAt(0));
  const forms = mode === 'proven' ? ['dyn', 'typed'] : mode === 'proventyped' ? ['typed'] : ['dyn'];
  const items = [];
  for (let i = 0; i < N; i++) {
    let steps; try { steps = buildSeq(R, meta, P, keys); } catch (e) { st.why['build-error'] = (st.why['build-error'] || 0) + 1; continue; }
    if (steps.length < 2) { st.why['short'] = (st.why['short'] || 0) + 1; continue; }
    st.seqs++;
    const J = runJsStable(meta, steps);
    if (J.why !== 'all') st.why[J.why.split(':')[0]] = (st.why[J.why.split(':')[0]] || 0) + 1;
    for (const form of forms) {
      const { line, n } = toRustLine(lib, form, steps, J.A.res, J.n);
      if (n < J.n) st.why['unrepresentable-cut'] = (st.why['unrepresentable-cut'] || 0) + 1;
      if (n < 2) { st.why['too-short-after-cut'] = (st.why['too-short-after-cut'] || 0) + 1; continue; }
      items.push({ steps: steps.slice(0, n), line, n, form });
      for (const s of steps.slice(0, n)) for (const a of s.args) { if ('v' in a) st.litArgs++; else st.refArgs++; }
    }
  }
  const rr = runRust(items.map(x => x.line));
  rr.forEach((x, i) => {
    const it = items[i]; st.rust[x.status] = (st.rust[x.status] || 0) + 1; st.compared++;
    st.stepsCompared += x.status === 'diff' ? x.step + 1 : x.status === 'same' ? it.n : Math.max(0, x.step);
    if (x.status === 'diff' || x.status === 'crash' || x.status === 'rust-hang-or-abort' || x.status === 'bad' || x.status === 'nofn') {
      const fnName = x.fn ? x.fn.split('::')[1] : '?';
      const sig = it.form + '|' + (x.fn || x.status) + '|' + (x.kind || '');
      const known = notClean.has(fnName);
      const S = st.sigs[sig] = st.sigs[sig] || { n: 0, known, shrunk: [] };
      S.n++;
      if (x.status === 'diff' && S.shrunk.length < 2) {
        const sh = shrink(meta, it.steps, it.form, { fn: x.fn, kind: x.kind, step: x.step });
        const fin = runJsStable(meta, sh.steps); const fl = toRustLine(lib, it.form, sh.steps, fin.A.res, fin.n); const fr = runRust([fl.line])[0];
        S.shrunk.push({ origLen: it.n, diffAt: x.step, len: sh.steps.length, oneCall: sh.oneCall, checks: sh.checks, steps: sh.steps, lit: sh.oneCall ? sh.lit : undefined, rust: fr, js: fin.A.res.map(r => ({ out: r.out, after: r.after })) });
      } else if (S.shrunk.length < 2) S.shrunk.push({ status: x.status, detail: x.detail, steps: it.steps });
    }
  });
  st.sec = Math.round((performance.now() - t0) / 1000);
  all.libs[lib] = st;
  console.log(lib, JSON.stringify({ seqs: st.seqs, compared: st.compared, steps: st.stepsCompared, ref: st.refArgs, lit: st.litArgs, rust: st.rust, why: st.why, sigs: Object.fromEntries(Object.entries(st.sigs).map(([k, v]) => [k, [v.n, v.known ? 'known' : 'NEW', v.shrunk.map(s => s.len + (s.oneCall ? '/1call' : ''))]])), sec: st.sec }));
  writeFileSync(AI + '/sq1/out/run_' + mode + (only ? '_' + only : '') + '.json', JSON.stringify(all, null, 1));
}
