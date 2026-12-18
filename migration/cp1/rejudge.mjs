// cp1/rejudge.mjs: re-judge ALL earlier outputs against the new recordings. Writes out/rejudge_<kind>.json (kinds: src1, ty1, lw1, lw1rust).
// usage: node rejudge.mjs [kind] [libFilter]
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import path from 'node:path';
import './lib/pins.mjs';
import { makeLwLoader, AI } from '../lw1/ts/harness.mjs';
import * as L from '../lw1/ts/lw1.mjs';
import { loadRecording, verifyLock, replayJs, replaySrc1, replayTy1, replayLw1Rust } from './lib/replay.mjs';
const CP = AI + '/cp1';
const kind = process.argv[2] || 'all'; const libF = process.argv[3];
const table = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
const libs = JSON.parse(readFileSync(AI + '/rb1/libs.json', 'utf8')).libs.map(l => l.name).filter(n => !libF || n === libF);
const recs = {}; const rec = (lib) => recs[lib] || (recs[lib] = loadRecording(lib));
const lockOk = {}; const lock = (lib) => lockOk[lib] || (lockOk[lib] = verifyLock(lib));
const save = (k, o) => writeFileSync(CP + '/out/rejudge_' + k + '.json', JSON.stringify(o, null, 1));
const out = {}; const ONLY = process.env.CP1_ONLY_FILE ? JSON.parse(readFileSync(process.env.CP1_ONLY_FILE, 'utf8')) : null;
// ---------------- src1 Rust ----------------
if (kind === 'all' || kind === 'src1') {
  const claimed = new Map();
  for (const l of readFileSync(AI + '/src1/out/rust_results.txt', 'utf8').split('\n')) { const p = l.split('\t'); if (p[0] === 'RESULT' && p.length >= 5) claimed.set(p[1] + '|' + p[2], { n: +p[3], bad: +p[4] }); }
  const res = {};
  for (const lib of libs) {
    const R = rec(lib); const pr = JSON.parse(readFileSync(AI + '/src1/out/print_' + lib + '.json', 'utf8')); const crate = pr.crate;
    for (const [fk, cases] of R.byFn) {
      if (ONLY && !ONLY.includes(lib + '/' + fk)) continue;
      const cl = claimed.get(lib + '|' + fk); const r = replaySrc1(lib, crate, fk, cases);
      res[lib + '/' + fk] = { lib, fn: fk, crate, claimed_pass: !!(cl && cl.n > 0 && cl.bad === 0), claimed_n: cl?.n ?? 0, recorded: cases.length, lock: lock(lib).ok, ...r };
      process.stdout.write(`src1 ${lib} ${fk} claimed=${res[lib + '/' + fk].claimed_pass} n=${r.n} bad=${r.bad} ${r.candidate !== 'ok' ? r.candidate : ''}\n`);
    }
  }
  save('src1' + (ONLY ? (process.env.CP1_TAG || '_redo') : '') + (libF ? '_' + libF : ''), res);
}
// ---------------- ty1 typed Rust ----------------
if (kind === 'all' || kind === 'ty1') {
  const ty = JSON.parse(readFileSync(AI + '/ty1/out/results.json', 'utf8')); const res = {};
  for (const t of ty) {
    if (!libs.includes(t.lib)) continue;
    const row = table.find(r => r.lib === t.lib && r.name === t.name); const fk = row.file + '::' + row.name; const R = rec(t.lib); const cases = R.byFn.get(fk) || [];
    const exe = AI + '/ty1/out/rust/' + t.key.replace('/', '__') + '.exe';
    const claimed = t.status === 'typed-pass';
    if (t.status === 'not-printable' || !t.params) { res[t.key] = { lib: t.lib, fn: fk, claimed_pass: false, status: t.status, recorded: cases.length, n: 0, bad: 0, skipped: {}, mismatches: [], candidate: 'not-printed' }; continue; }
    const r = replayTy1(t.lib, fk, exe, t.params, t.ret, t.throws, cases);
    res[t.key] = { lib: t.lib, fn: fk, claimed_pass: claimed, status: t.status, types: t.params, ret: t.ret, exe, recorded: cases.length, lock: lock(t.lib).ok, ...r };
    process.stdout.write(`ty1 ${t.key} claimed=${claimed} n=${r.n} bad=${r.bad} skipped=${JSON.stringify(r.skipped)}\n`);
  }
  save('ty1' + (libF ? '_' + libF : ''), res);
}
// ---------------- lw1 terms ----------------
if (kind === 'all' || kind === 'lw1') {
  const lf = JSON.parse(readFileSync(AI + '/lw1/out/funcs.json', 'utf8')); const res = {};
  for (const lib of libs) {
    const lw = makeLwLoader(); const R = rec(lib);
    for (const row of table.filter(r => r.lib === lib)) {
      const fk = row.file + '::' + row.name; const all = R.byFn.get(fk) || []; const stride = Math.max(1, Math.ceil(all.length / 700)); const cases = all.filter((_, i) => i % stride === 0);   // LW1 evaluator is slow: stride sample of <= 700 recorded cases
      const file = path.join(AI, 'rb1/repos', lib, 'package', row.file).replace(/\\/g, '/');
      const claim = lf.find(x => x.lib === lib && x.file === row.file && x.name === row.name);
      let f = null; try { f = lw.get(file, row.name); } catch (e) { }
      if (typeof f !== 'function') { res[lib + '/' + fk] = { lib, fn: fk, claimed_pass: claim?.status === 'pass', recorded: cases.length, n: 0, bad: 0, skipped: {}, mismatches: [], candidate: 'no-lw-fn' }; continue; }
      L.ctx.cap = 4000000;
      const r = replayJs(lib, cases, (args) => { L.ctx.steps = 0; try { return { v: f.apply(undefined, args) }; } catch (e) { if (e instanceof L.HangError) { const h = new Error('cap'); h.name = 'HangError'; throw h; } throw e; } });
      res[lib + '/' + fk] = { lib, fn: fk, claimed_pass: claim?.status === 'pass', claimed_n: claim?.cmp?.n ?? 0, recorded: cases.length, lock: lock(lib).ok, ...r, candidate: 'ok' };
      process.stdout.write(`lw1 ${lib} ${fk} n=${r.n} bad=${r.bad} skipped=${JSON.stringify(r.skipped)}\n`);
    }
  }
  save('lw1' + (libF ? '_' + libF : ''), res);
}
// ---------------- lw1 printed Rust (the p2 proof targets) ----------------
if (kind === 'all' || kind === 'lw1rust') {
  const P2 = JSON.parse(readFileSync(AI + '/p2/out/RESULTS.json', 'utf8')); const res = {};
  for (const [i, p] of Object.entries(P2.rust)) {
    if (!libs.includes(p.lib)) continue;
    const row = table.find(r => r.lib === p.lib && r.name === p.name); const fk = row.file + '::' + row.name; const cases = rec(p.lib).byFn.get(fk) || [];
    const exe = AI + '/p2/data/rustbin/' + p.lib + '__' + p.name + '.exe';
    const r = replayLw1Rust(p.lib, fk, exe, p.params, p.ret, cases);
    res[p.lib + '/' + fk] = { lib: p.lib, fn: fk, p2_index: +i, p2_final: p.final, p2_status: p.status, p2_cuts: p.active_cuts, p2_why: p.why, params: p.params, ret: p.ret, exe, recorded: cases.length, lock: lock(p.lib).ok, ...r };
    process.stdout.write(`lw1rust ${p.lib} ${fk} p2=${p.final} n=${r.n} bad=${r.bad} skipped=${JSON.stringify(r.skipped)}\n`);
  }
  save('lw1rust' + (libF ? '_' + libF : ''), res);
}
