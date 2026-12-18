// e2e EXTRA JUDGE (PR2, from pr1/tools/judge_extra.mjs = copy of t4/gate/judge.mjs): replays cp1's hash-locked recordings (cp1/rec/*.cases.jsonl, read only) against the T3 typed Rust exes.
// Same method as cp1/lib/replay.mjs replayTy1, with two fixes: (1) JS null is NOT an Option (outside the typed domain), (2) record and date types are replayable.
// usage: node judge.mjs [libFilter]   -> out/rejudge_ty1.json   (env RESULTS=results_partial.json to judge a partial run)
import { readFileSync, writeFileSync, existsSync, mkdirSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import '../../cp1/lib/pins.mjs';
import { loadRecording, verifyLock, diffCase } from '../../cp1/lib/replay.mjs';
import { enc, dec, isEngineErr } from '../../cp1/lib/codec.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)).split(path.sep).join('/'); const AI = path.resolve(HERE, '../..').split(path.sep).join('/');
const TY = AI + '/t4/ty1';
const sha = (s) => createHash('sha256').update(s).digest('hex');
const libF = process.argv[2];
const table = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
const hexf = (x) => { if (Number.isNaN(x)) return 'NaN'; const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const unf = (s) => '[' + [...Array(s.length).keys()].map(i => s.charCodeAt(i)).join(',') + ']';
// type text (tstr form) -> tree
function parseTy(s) {
  let i = 0;
  const ident = () => { const m = /^[A-Za-z_]\w*/.exec(s.slice(i)); i += m[0].length; return m[0]; };
  const ty = () => {
    if (s[i] === '{') { i++; const f = []; while (s[i] !== '}') { const k = ident(); i++; f.push([k, ty()]); if (s[i] === ',') i++; } i++; return { rec: f }; }
    const id = ident(); if (id === 'Tup') { i++; const es = [ty()]; while (s[i] === ',') { i++; es.push(ty()); } i++; return { tup: es }; }
    if (id === 'Uni') { i++; const alts = [ident()]; while (s[i] === '|') { i++; alts.push(ident()); } i++; return { uni: alts }; }
    if (id === 'Vec' || id === 'Option' || id === 'Nul' || id === 'OptIn') { i++; const e = ty(); i++; return id === 'Vec' ? { vec: e } : id === 'Nul' ? { nul: e } : id === 'OptIn' ? { opt: e, pres: true } : { opt: e }; } return id;
  };
  return ty();
}
function tyEnc(v, t) {
  if (t === 'num') return typeof v === 'number' ? '"' + hexf(v) + '"' : null;
  if (t === 'bool') return typeof v === 'boolean' ? String(v) : null;
  if (t === 'str') return typeof v === 'string' ? unf(v) : null;
  if (t === 'date') return v instanceof Date ? '"' + hexf(v.getTime()) + '"' : null;
  if (t === 'void') return v === undefined ? 'null' : null;
  if (t.opt) return v === undefined ? 'null' : v === null ? null : tyEnc(v, t.opt);      // null is NOT undefined: outside the domain
  if (t.tup) { if (!Array.isArray(v) || v.length !== t.tup.length) return null; const xs = v.map((x, i) => tyEnc(x, t.tup[i])); return xs.includes(null) ? null : '[' + xs.join(',') + ']'; }
  if (t.uni) { if (typeof v === 'number' && t.uni.includes('num')) return '{"n":"' + hexf(v) + '"}'; if (typeof v === 'string' && t.uni.includes('str')) return '{"s":' + unf(v) + '}'; if (typeof v === 'boolean' && t.uni.includes('bool')) return '{"b":' + v + '}'; return null; }
  if (t.nul) return v === null ? 'null' : v === undefined ? null : tyEnc(v, t.nul);       // T4: Nul<T> = T or JS null; undefined is outside the domain
  if (t.vec) { if (!Array.isArray(v)) return null; for (let i = 0; i < v.length; i++) if (!(i in v)) return null;   // holes (sparse arrays) are outside the domain
       const xs = v.map(x => tyEnc(x, t.vec)); return xs.includes(null) ? null : '[' + xs.join(',') + ']'; }
  if (t.rec) {
    if (v === null || typeof v !== 'object' || Array.isArray(v) || Object.getPrototypeOf(v) !== Object.prototype) return null; const parts = []; const names = new Set(t.rec.map(x => x[0]));
    for (const k of Object.keys(v)) if (!names.has(k)) return null;                       // extra own fields: outside the domain
    for (const [k, ft] of t.rec) { if (k in v) { if (v[k] === undefined && (!ft.opt || ft.pres)) return null; const x = tyEnc(v[k], ft); if (x === null) return null; parts.push(JSON.stringify(k) + ':' + x); } else if (!ft.opt) return null; }
    return '{' + parts.join(',') + '}';
  }
  return null;
}
function tyDec(j, t) {
  if (t === 'num') return j === 'NaN' ? NaN : (() => { const b = new DataView(new ArrayBuffer(8)); b.setBigUint64(0, BigInt('0x' + j)); return b.getFloat64(0); })();
  if (t === 'date') return new Date(j === 'NaN' ? NaN : tyDec(j, 'num'));
  if (t === 'bool') return j; if (t === 'str') return String.fromCharCode(...j); if (t === 'void') return undefined;
  if (t.opt) return j === null ? undefined : tyDec(j, t.opt);
  if (t.nul) return j === null ? null : tyDec(j, t.nul);
  if (t.tup) return j.map((x, i) => tyDec(x, t.tup[i]));
  if (t.uni) { const k = Object.keys(j)[0]; return tyDec(j[k], k === 'n' ? 'num' : k === 's' ? 'str' : 'bool'); }
  if (t.vec) return j.map(x => tyDec(x, t.vec));
  if (t.rec) { const o = {}; for (const [k, ft] of t.rec) { if (k in j) o[k] = tyDec(j[k], ft); } return o; }   // T4: a key is present exactly when the Rust encoder wrote it (always-present fields write null for undefined)
  throw new Error('type ' + JSON.stringify(t));
}
function mk(lib, c, d, got) { const mid = sha(lib + '|' + c.fn + '|' + c.id).slice(0, 10); return { mid, id: c.id, fn: c.fn, path: d.path, kind: d.kind, src: c.src, in: c.in, want: d.kind === 'after' ? c.after : c.out, got: d.kind === 'after' ? got.after : got.out }; }
function replay(lib, exePath, types, ret, cases) {
  const res = { n: 0, bad: 0, skipped: {}, mismatches: [], candidate: existsSync(exePath) ? 'ok' : 'no-exe' }; if (!existsSync(exePath)) return res;
  const skip = (k) => { res.skipped[k] = (res.skipped[k] || 0) + 1; };
  const T = types.map(parseTy), RT = parseTy(ret); const rows = [];
  for (const c of cases) {
    if (c.nd || JSON.stringify(c.out).includes('$any')) { skip('wildcard'); continue; }
    const args = c.in.map(dec); const a = args.slice(0, T.length); while (a.length < T.length) a.push(undefined);
    if (args.length > T.length && args.slice(T.length).some(x => x !== undefined)) { skip('outside typed domain (extra args)'); continue; }
    const e = T.map((t, i) => tyEnc(a[i], t)); if (e.includes(null)) { skip('outside typed domain (arg types)'); continue; }
    rows.push({ c, line: '[' + e.join(',') + ']' });
  }
  if (!rows.length) return res;
  const r = spawnSync(exePath, [], { input: rows.map(x => x.line).join('\n') + '\n', encoding: 'utf8', timeout: 120000, maxBuffer: 1 << 28 });
  const got = (r.stdout || '').split('\n').filter(x => x !== '');
  rows.forEach((row, i) => {
    const c = row.c; res.n++; let g; const line = got[i];
    try {
      if (line === undefined) g = { out: { $throw: { name: 'CRASH', msg: (r.stderr || '').slice(0, 80), engine: false } }, after: c.in };
      else if (line.startsWith('V ')) g = { out: { ok: enc(tyDec(JSON.parse(line.slice(2)), RT)) }, after: c.in };
      else if (line.startsWith('E ')) { const sp = line.indexOf(' ', 2); const name = line.slice(2, sp); const msg = String.fromCharCode(...JSON.parse(line.slice(sp + 1))); g = { out: { $throw: { name, msg, engine: isEngineErr(name, msg) } }, after: c.in }; }
      else g = { out: { $throw: { name: 'BADLINE', msg: line.slice(0, 60), engine: false } }, after: c.in };
    } catch (e) { g = { out: { $throw: { name: 'DECODE', msg: String(e.message).slice(0, 60), engine: false } }, after: c.in }; }
    const d = diffCase(c, g); if (d) { res.bad++; if (res.mismatches.length < 25) res.mismatches.push(mk(lib, c, d, g)); }
  });
  return res;
}
// ---- e2e driver: replay typed exes on the EXTRA typed-domain recordings e2e/rec_extra/<lib>.extra.cases.jsonl (made by pr1/tools/record_extra.mjs, real library).
// Lock = recording sha256 unchanged AND original library source unchanged (same rule as cp1 verifyLock). No lock -> nothing is replayed.
// usage: node judge_extra.mjs TASKS.json OUT.json   TASKS = {lib, tasks:[{fn, exe, types, ret}]}
const REC = AI + '/e2e/rec_extra';
const T = JSON.parse(readFileSync(process.argv[2], 'utf8')); const lib = T.lib; const out = { lock: null, results: {} };
const cf = REC + '/' + lib + '.extra.cases.jsonl', lf = REC + '/' + lib + '.extra.lock.json';
if (existsSync(cf) && existsSync(lf)) {
  const text = readFileSync(cf, 'utf8'); const lock = JSON.parse(readFileSync(lf, 'utf8'));
  const libs = JSON.parse(readFileSync(AI + '/rb1/libs.json', 'utf8')).libs.find(l => l.name === lib);
  const h = {}; for (const f of libs.files) h[f] = sha(readFileSync(AI + '/rb1/repos/' + lib + '/package/' + f, 'utf8'));
  const lockOk = sha(text) === lock.recording_sha256 && sha(JSON.stringify(h)) === lock.source_fingerprint;
  out.lock = { ok: lockOk, why: lockOk ? '' : 'extra recording or library source changed since recording' };
  const lines = text.split('\n').filter(Boolean).slice(1).map(l => JSON.parse(l)); const counts = {};
  for (const c of lines) counts[c.fn] = (counts[c.fn] || 0) + 1; out.counts = counts;
  if (lockOk) for (const tk of T.tasks) {
    const cases = lines.filter(c => c.fn === tk.fn); if (!cases.length) continue;
    out.results[tk.fn] = { recorded: cases.length, ...replay(lib, tk.exe, tk.types, tk.ret, cases) };
  }
}
writeFileSync(process.argv[3], JSON.stringify(out, null, 1));
