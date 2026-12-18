// cp1/record.mjs: RECORDER. For each frozen function: build inputs (lib/inputs.mjs), run the REAL function twice (pass A pinned clock+random; pass B shifted clock,
// other random seed, fresh module load), wildcard what changed, write rec/<lib>.cases.jsonl (header + one line per case) and rec/<lib>.lock.json (hash lock).
// usage: node record.mjs [libFilter]
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import path from 'node:path';
import { createHash } from 'node:crypto';
import { makeRealLoader, callReal, findFns, ts, AI } from '../lw1/ts/harness.mjs';
import { clone } from '../lw1/ts/inputs.mjs';
import { enc, key, isEngineErr } from './lib/codec.mjs';
import { buildInputs } from './lib/inputs.mjs';
const CP = AI + '/cp1';
// ---- pins (installed AFTER the harness import, so they replace its own)
import { PIN, reseed, RealDateClass as RealDate, protoCheckAndRestore } from './lib/pins.mjs';
const sha = (s) => createHash('sha256').update(s).digest('hex');
export function outcome(r) {
  if (r.hang) return { hang: 1 };
  if ('e' in r) { const e = r.e; const name = e && e.name ? String(e.name) : typeof e; const msg = e && e.message !== undefined ? String(e.message) : String(e); return { $throw: { name, msg, engine: isEngineErr(name, msg) } }; }
  return { ok: enc(r.v) };
}
// merge two outcomes: wildcard what changed between runs; returns [merged, ndPaths]
function merge(a, b, p = 'out') {
  const nd = [];
  const m = (x, y, path) => {
    if (JSON.stringify(x) === JSON.stringify(y)) return x;
    if (Array.isArray(x) && Array.isArray(y) && x.length === y.length) return x.map((v, i) => m(v, y[i], path + '[' + i + ']'));
    if (x && y && typeof x === 'object' && typeof y === 'object' && !Array.isArray(x) && !Array.isArray(y) && Object.keys(x).join() === Object.keys(y).join()) { const o = {}; for (const k of Object.keys(x)) o[k] = m(x[k], y[k], path + '.' + k); return o; }
    nd.push(path); return { $any: 1 };
  };
  return [m(a, b, p), nd];
}
function runPass(rows, realF, label, budgetMs = 12000) {
  let hangs = 0; const t0 = Date.now ? performance.now() : 0;   // a function that hangs on many inputs: stop running after 25 hangs (the rest are counted as hang, not recorded)
  return rows.map(args => { if (hangs > 25 || performance.now() - t0 > budgetMs) return { o: { hang: 1 }, after: null }; const a = clone(args); reseed(); const r = callReal(realF, a); const pol = protoCheckAndRestore(); const o = outcome(r); if (o.hang) hangs++; return { o, after: enc(a), heavy: !!r.heavy, pol }; });
}
export function sourceFingerprint(lib, files) {
  const h = {}; for (const f of files) h[f] = sha(readFileSync(AI + '/rb1/repos/' + lib + '/package/' + f, 'utf8'));
  return { files: h, all: sha(JSON.stringify(h)) };
}
const only = process.argv[2]; const onlyFn = process.argv[3];
const table = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
const libsJ = JSON.parse(readFileSync(AI + '/rb1/libs.json', 'utf8')).libs;
const RECDIR = process.env.CP1_REC_DIR || (CP + '/rec'); mkdirSync(RECDIR, { recursive: true });
const summary = {};
for (const L of libsJ) {
  if (only && L.name !== only) continue;
  const rows = table.filter(r => r.lib === L.name);
  const fp = sourceFingerprint(L.name, L.files);
  const lines = []; const per = {};
  for (const row of rows) {
    const file = path.join(AI, 'rb1/repos', row.lib, 'package', row.file).replace(/\\/g, '/');
    const fkey = row.file + '::' + row.name; if (onlyFn && row.name !== onlyFn) continue; if (process.env.CP1_LOG) console.error('fn', fkey); const st = per[fkey] = { cases: 0, hang: 0, nd: 0, nd_paths: {}, bySrc: {}, thrown: 0, values: 0, distinct: 0, status: 'ok' };
    try {
      const text = readFileSync(file, 'utf8'); const sf = ts.createSourceFile(file, text, ts.ScriptTarget.ES2022, true, ts.ScriptKind.JS);
      const fns = findFns(sf);
      const cands = fns.filter(f => f.name === row.name || (row.name === 'module.exports' && /^(module\.exports|default)$/.test(f.name)));
      const node = (cands.find(c => c.node.parameters.length === (row.types || []).length) || cands[0]).node;
      const inputs = buildInputs({ lib: row.lib, file: row.file, name: row.name, fnNode: node, sf, text });
      // pass A (pinned) and pass B (shifted clock, other seed, fresh load)
      PIN.now = 1700000000000; PIN.seed = 123456789; reseed(); const realA = makeRealLoader().get(file, row.name);
      if (typeof realA !== 'function') { st.status = 'no-real-fn'; continue; }
      const seen = new Set(); const uniq = [];
      for (const inp of inputs) { let k; try { k = key(enc(inp.args)); } catch { continue; } if (seen.has(k)) continue; seen.add(k); uniq.push({ ...inp, k }); }
      const A = runPass(uniq.map(u => u.args), realA);
      PIN.now = 1700000000000 + 86400123; PIN.seed = 987654321; reseed(); const realB = makeRealLoader().get(file, row.name);
      const B = runPass(uniq.map((u, i) => A[i].o.hang ? [] : u.args), realB, 'B', 30000);
      PIN.now = 1700000000000; PIN.seed = 123456789; reseed();
      const distinct = new Set();
      uniq.forEach((u, i) => {
        if (A[i].o.hang || B[i].o.hang) { st.hang++; return; }
        if (JSON.stringify(A[i].o).length > 400000 || (A[i].after && JSON.stringify(A[i].after).length > 400000)) { st.huge = (st.huge || 0) + 1; return; }   // giant outputs are left out and counted
        if (A[i].heavy) { /* kept: heavy only means slow */ }
        const kinds = (A[i].o.$throw ? 't' : 'v') + (B[i].o.$throw ? 't' : 'v');
        let out, nd = [], after, nda = [];
        if (kinds === 'vt' || kinds === 'tv') { out = { ok: { $any: 1 } }; nd = ['out(kind)']; }
        else if (kinds === 'tt') { const same = JSON.stringify(A[i].o) === JSON.stringify(B[i].o); out = same ? A[i].o : { $throw: { name: A[i].o.$throw.name, msg: '', engine: true } }; if (!same) nd = ['out.msg']; }
        else { const [mo, p] = merge(A[i].o.ok, B[i].o.ok, 'out'); out = { ok: mo }; nd = p; }
        const [ma, pa] = merge(A[i].after, B[i].after, 'after'); after = ma; nda = pa;
        const id = sha(fkey + '|' + u.k).slice(0, 12);
        const rec = { fn: fkey, id, src: u.src, in: JSON.parse(u.k), out, after }; if (A[i].pol && A[i].pol.length) rec.pollutes = A[i].pol;
        const ndAll = [...nd, ...nda]; if (ndAll.length) { rec.nd = ndAll; st.nd++; for (const p of ndAll) st.nd_paths[p] = (st.nd_paths[p] || 0) + 1; }
        lines.push(JSON.stringify(rec)); st.cases++; st.bySrc[u.src] = (st.bySrc[u.src] || 0) + 1;
        if (out.$throw) st.thrown++; else { st.values++; distinct.add(JSON.stringify(out.ok).slice(0, 200)); }
      });
      st.distinct = distinct.size;
    } catch (e) { st.status = 'error: ' + String(e && e.message || e).slice(0, 200); if (process.env.CP1_LOG) console.error(e && e.stack); }
  }
  const body = lines.join('\n') + '\n';
  const header = { $header: { lib: L.name, version: L.version, source: fp, pins: { clock: 1700000000000, randomSeed: 123456789, passB: { clockShift: 86400123, seed: 987654321 } }, codec: 'cp1/lib/codec.mjs v1', created: new Date(RealDate.now()).toISOString() } };
  const headerLine = JSON.stringify(header);
  writeFileSync(RECDIR + '/' + L.name + '.cases.jsonl', headerLine + '\n' + body);
  const lock = { lib: L.name, source_fingerprint: fp.all, recording_sha256: sha(headerLine + '\n' + body), n_cases: lines.length, per_fn: Object.fromEntries(Object.entries(per).map(([k, v]) => [k, { cases: v.cases, status: v.status }])) };
  writeFileSync(RECDIR + '/' + L.name + '.lock.json', JSON.stringify(lock, null, 1));
  writeFileSync(RECDIR + '/' + L.name + '.stats.json', JSON.stringify(per, null, 1));
  summary[L.name] = { cases: lines.length, fns: Object.keys(per).length, nd_cases: Object.values(per).reduce((a, v) => a + v.nd, 0), hang: Object.values(per).reduce((a, v) => a + v.hang, 0), bad: Object.entries(per).filter(([, v]) => v.status !== 'ok').map(([k, v]) => k + ':' + v.status) };
  console.log(L.name, JSON.stringify(summary[L.name]));
}
if (!only) writeFileSync(CP + '/out/record_summary.json', JSON.stringify(summary, null, 1));
