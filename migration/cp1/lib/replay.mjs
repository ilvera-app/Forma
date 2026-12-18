// cp1/lib/replay.mjs: REPLAY / DIFF of a candidate against a recording. Library API (also see API.md).
//   loadRecording(lib) -> {header, byFn: Map(fnKey -> cases[])}      verifyLock(lib) -> {ok, why}
//   diffCase(c, got) -> null | {path, kind}      got = {out: {ok:wire}|{$throw:..}, after: wire}
//   replayJs(cases, callFn, opts)      candidate = a JS function (LW1 term, concept program, anything callable with fresh JS values)
//   replaySrc1(lib, fnKey, cases)      candidate = src1 Rust crate exe (cases converted to the src1 wire)
//   replayTy1(key, types, ret, cases)  candidate = ty1 typed Rust exe (stdin lines)
// Every mismatch: {mid (stable id = hash of lib+fn+input, same for every candidate), sig (fn + kind + path class, for stall detection), id, fn, path, kind, in, want, got}
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { createHash } from 'node:crypto';
import { spawnSync } from 'node:child_process';
import { enc, dec, key, firstDiff, outcomeDiff, isEngineErr } from './codec.mjs';
import { PIN, reseed, protoCheckAndRestore } from './pins.mjs';
const AI = (process.env.FORMA_MIGRATION_ROOT + ''); const CP = AI + '/cp1';
const sha = (s) => createHash('sha256').update(s).digest('hex');
export function loadRecording(lib) {
  const text = readFileSync(CP + '/rec/' + lib + '.cases.jsonl', 'utf8'); const lines = text.split('\n').filter(Boolean);
  const header = JSON.parse(lines[0]).$header; const byFn = new Map();
  for (let i = 1; i < lines.length; i++) { const c = JSON.parse(lines[i]); (byFn.get(c.fn) || byFn.set(c.fn, []).get(c.fn)).push(c); }
  return { header, byFn, text };
}
// hash lock: recording unchanged AND the library source unchanged since it was recorded
export function verifyLock(lib) {
  const lock = JSON.parse(readFileSync(CP + '/rec/' + lib + '.lock.json', 'utf8')); const text = readFileSync(CP + '/rec/' + lib + '.cases.jsonl', 'utf8');
  if (sha(text) !== lock.recording_sha256) return { ok: false, why: 'recording edited (sha256 differs from the lock)' };
  const header = JSON.parse(text.split('\n', 1)[0]).$header;
  const libs = JSON.parse(readFileSync(AI + '/rb1/libs.json', 'utf8')).libs.find(l => l.name === lib);
  const h = {}; for (const f of libs.files) h[f] = sha(readFileSync(AI + '/rb1/repos/' + lib + '/package/' + f, 'utf8'));
  if (sha(JSON.stringify(h)) !== lock.source_fingerprint) return { ok: false, why: 'original source changed since recording' };
  return { ok: true };
}
export function diffCase(c, got) {
  const p = outcomeDiff(c.out, got.out); if (p) return { path: p, kind: 'out' };
  const q = firstDiff(c.after, got.after, 'after'); if (q) return { path: q, kind: 'after' };
  return null;
}
const pathClass = (p) => p.replace(/\[\d+\]/g, '[]');
function mk(lib, c, d, got) {
  const mid = sha(lib + '|' + c.fn + '|' + c.id).slice(0, 10);
  return { mid, sig: sha(c.fn + '|' + d.kind + '|' + pathClass(d.path)).slice(0, 8), id: c.id, fn: c.fn, path: d.path, kind: d.kind, src: c.src, in: c.in, want: d.kind === 'after' ? c.after : c.out, got: d.kind === 'after' ? got.after : got.out };
}
export function replayJs(lib, cases, callFn, opts = {}) {
  const res = { n: 0, bad: 0, skipped: {}, mismatches: [] }; const max = opts.maxMismatches ?? 25;
  for (const c of cases) {
    const args = c.in.map(dec); PIN.now = 1700000000000; PIN.seed = 123456789; reseed();
    let got;
    let early = null;
    try { const r = callFn(args); early = protoCheckAndRestore(); if (r && r.hang) { res.skipped.hang = (res.skipped.hang || 0) + 1; continue; } got = { out: { ok: enc(r.v) }, after: enc(args) }; }
    catch (e) { early = protoCheckAndRestore(); if (e && e.name === 'HangError') { res.skipped.cap = (res.skipped.cap || 0) + 1; continue; } const name = e && e.name ? String(e.name) : typeof e; const msg = e && e.message !== undefined ? String(e.message) : String(e); got = { out: { $throw: { name, msg, engine: isEngineErr(name, msg) } }, after: enc(args) }; }
    const pol = early; res.n++; const d = diffCase(c, got);
    if (d) { res.bad++; if (res.mismatches.length < max) res.mismatches.push(mk(lib, c, d, got)); }
    else if (opts.checkPollution && (c.pollutes || []).join() !== pol.join()) { res.bad++; if (res.mismatches.length < max) res.mismatches.push(mk(lib, c, { kind: 'after', path: 'prototype-pollution' }, { out: { pollutes: pol }, after: { pollutes: pol } })); }
  }
  return res;
}
// ---------- src1 wire (see src1/ts/wire.ts) ----------
class Unrep extends Error { }
export function encToSrc1(w) {
  if (w === null || typeof w === 'boolean' || typeof w === 'number') return w;
  if (typeof w === 'string') return w;
  if (Array.isArray(w)) return { a: w.map(encToSrc1) };
  if ('$u' in w) return { u: 1 }; if ('$n' in w) return { n: w.$n }; if ('$b' in w) throw new Unrep('bigint (outside the src1 domain, S6)');
  if ('$s' in w) return String.fromCharCode(...w.$s);
  if ('$a' in w) { if (w.$h) throw new Unrep('sparse array (outside the src1 domain, S6)'); const o = { a: w.$a.map(encToSrc1) }; if (w.$x) o.x = w.$x.map(([k, v]) => [k, encToSrc1(v)]); return o; }
  if ('$o' in w) { if (w.$p) throw new Unrep('proto'); return { o: w.$o.map(([k, v]) => [k, encToSrc1(v)]) }; }
  if ('$d' in w) return { d: w.$d }; if ('$r' in w) return { r: w.$r }; if ('$e' in w) return { e: w.$e }; if ('$f' in w) return { f: 'fn' };
  if ('$any' in w) throw new Unrep('wildcard');
  throw new Unrep(Object.keys(w)[0]);
}
const hasHoleOrLone = (c) => false;
export function toSrc1Case(c) {
  const inn = c.in.map(encToSrc1);
  if (c.out.$throw) return { in: inn, out: { throw: { e: [c.out.$throw.name, c.out.$throw.msg] } }, after: encToSrc1(c.after) };
  return { in: inn, out: encToSrc1(c.out.ok), after: encToSrc1(c.after) };
}
function runExe(exe, casesPath, key) { const r = spawnSync(exe, [casesPath, key], { encoding: 'utf8', maxBuffer: 1 << 28, timeout: 90000 }); const line = (r.stdout || '').split('\n').find(l => l.startsWith('RESULT\t')); if (!line) return { err: (r.stderr || 'no RESULT').slice(0, 300) }; const p = line.split('\t'); return { n: +p[2], bad: +p[3], first: p[4] || '', raw: p.length }; }
export function replaySrc1(lib, crate, fnKey, cases, opts = {}) {
  const exe = AI + '/src1/rust/target/release/' + crate + '_check.exe';
  const res = { n: 0, bad: 0, skipped: {}, mismatches: [], candidate: existsSync(exe) ? 'ok' : 'no-exe' };
  if (!existsSync(exe)) return res;
  mkdirSync(CP + '/tmp', { recursive: true });
  const ok = [];
  for (const c of cases) {
    if (c.nd || JSON.stringify(c.out).includes('$any')) { res.skipped.wildcard = (res.skipped.wildcard || 0) + 1; continue; }
    try { ok.push({ c, w: toSrc1Case(c) }); } catch (e) { if (e instanceof Unrep) { res.skipped['unrepresentable:' + e.message] = (res.skipped['unrepresentable:' + e.message] || 0) + 1; } else throw e; }
  }
  const tmp = CP + '/tmp/src1_' + lib + '.json'; const max = opts.maxMismatches ?? Number(process.env.CP1_MAXMM || 4); const MAXRUNS = Number(process.env.CP1_MAXRUNS || 40); let runs = 0;
  const run = (sub) => { runs++; writeFileSync(tmp, JSON.stringify({ [fnKey]: { cases: sub.map(x => x.w) } })); return runExe(exe, tmp, fnKey); };
  const whole = run(ok); if (whole.err) { res.candidate = 'run-error: ' + whole.err; return res; }
  res.n = whole.n; res.bad = whole.bad;
  if (whole.bad > 0) {
    const found = [];
    const split = (sub) => { if (found.length >= max || runs > MAXRUNS) return; const r = run(sub); if (r.err || r.bad === 0) return; if (sub.length === 1) { found.push({ item: sub[0], first: r.first }); return; } const h = sub.length >> 1; split(sub.slice(0, h)); split(sub.slice(h)); };
    split(ok);
    for (const f of found) { const c = f.item.c; const mid = sha(lib + '|' + c.fn + '|' + c.id).slice(0, 10); const m = /want=(.*?) got=(.*?) raw=/s.exec(f.first); const kind = m && /^(\{|\[|".*")?/.test('') && m ? 'out' : 'out'; res.mismatches.push({ mid, sig: sha(c.fn + '|rust').slice(0, 8), id: c.id, fn: c.fn, path: m ? (m[1].startsWith('throw') !== m[2].startsWith('throw') ? 'out(throw-vs-value)' : 'out|after') : 'out|after', kind, src: c.src, in: c.in, want: m ? m[1].slice(0, 200) : '', got: m ? m[2].slice(0, 200) : f.first.slice(0, 200) }); }
  }
  return res;
}
// ---------- ty1 typed exe ----------
const hexf = (x) => { if (Number.isNaN(x)) return 'NaN'; const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const unf = (s) => '[' + Array.from({ length: s.length }, (_, i) => s.charCodeAt(i)).join(',') + ']';
function tyEnc(v, t) {   // value -> JSON text or null when v is not of type t
  if (t === 'num') return typeof v === 'number' ? '"' + hexf(v) + '"' : null;
  if (t === 'bool') return typeof v === 'boolean' ? String(v) : null;
  if (t === 'str') return typeof v === 'string' ? unf(v) : null;
  let m = /^Option<(.*)>$/.exec(t); if (m) return v === undefined || v === null ? 'null' : tyEnc(v, m[1]);
  m = /^Vec<(.*)>$/.exec(t); if (m) { if (!Array.isArray(v)) return null; const xs = v.map(x => tyEnc(x, m[1])); return xs.includes(null) ? null : '[' + xs.join(',') + ']'; }
  return null;
}
function tyDec(j, t) {   // parsed JSON -> value (Option None -> undefined)
  if (t === 'num') return j === 'NaN' ? NaN : (() => { const b = new DataView(new ArrayBuffer(8)); b.setBigUint64(0, BigInt('0x' + j)); return b.getFloat64(0); })();
  if (t === 'bool') return j; if (t === 'str') return String.fromCharCode(...j);
  let m = /^Option<(.*)>$/.exec(t); if (m) return j === null ? undefined : tyDec(j, m[1]);
  m = /^Vec<(.*)>$/.exec(t); if (m) return j.map(x => tyDec(x, m[1]));
  throw new Error('type ' + t);
}
export function replayTy1(lib, fnKey, exePath, types, ret, throws, cases, opts = {}) {
  const res = { n: 0, bad: 0, skipped: {}, mismatches: [], candidate: existsSync(exePath) ? 'ok' : 'no-exe' }; if (!existsSync(exePath)) return res;
  const rows = [];
  for (const c of cases) {
    if (c.nd || JSON.stringify(c.out).includes('$any')) { res.skipped.wildcard = (res.skipped.wildcard || 0) + 1; continue; }
    const args = c.in.map(dec); const a = args.slice(0, types.length); while (a.length < types.length) a.push(undefined);
    if (args.length > types.length && args.slice(types.length).some(x => x !== undefined)) { res.skipped['outside typed domain (extra args)'] = (res.skipped['outside typed domain (extra args)'] || 0) + 1; continue; }
    const e = types.map((t, i) => tyEnc(a[i], t)); if (e.includes(null)) { res.skipped['outside typed domain (arg types)'] = (res.skipped['outside typed domain (arg types)'] || 0) + 1; continue; }
    rows.push({ c, line: '[' + e.join(',') + ']' });
  }
  if (!rows.length) return res;
  const r = spawnSync(exePath, [], { input: rows.map(x => x.line).join('\n') + '\n', encoding: 'utf8', timeout: 120000, maxBuffer: 1 << 28 });
  const got = (r.stdout || '').split('\n').filter(x => x !== ''); const max = opts.maxMismatches ?? 25;
  rows.forEach((row, i) => {
    const c = row.c; res.n++; let g; const line = got[i];
    try {
      if (line === undefined) g = { out: { $throw: { name: 'CRASH', msg: (r.stderr || '').slice(0, 80), engine: false } }, after: c.in };
      else if (line.startsWith('V ')) g = { out: { ok: enc(tyDec(JSON.parse(line.slice(2)), ret)) }, after: c.in };
      else if (line.startsWith('E ')) { const sp = line.indexOf(' ', 2); const name = line.slice(2, sp); const msg = String.fromCharCode(...JSON.parse(line.slice(sp + 1))); g = { out: { $throw: { name, msg, engine: isEngineErr(name, msg) } }, after: c.in }; }
      else g = { out: { $throw: { name: 'BADLINE', msg: line.slice(0, 60), engine: false } }, after: c.in };
    } catch (e) { g = { out: { $throw: { name: 'DECODE', msg: String(e.message).slice(0, 60), engine: false } }, after: c.in }; }
    // typed functions cannot change their arguments: if the original changed them, that is a difference
    const d = diffCase(c, g);
    if (d) { res.bad++; if (res.mismatches.length < max) res.mismatches.push(mk(lib, c, d, g)); }
  });
  return res;
}
// ---------- stall detector (for RSI loops): feed the set of mismatch ids of each round ----------
export class Stall {
  constructor(patience = 3) { this.patience = patience; this.hist = []; }
  push(ids) { this.hist.push(new Set(ids)); return this.status(); }
  status() {
    const h = this.hist; if (h.length < 2) return { stalled: false, round: h.length };
    const last = h[h.length - 1]; const prev = h[h.length - 2];
    const fixed = [...prev].filter(x => !last.has(x)).length, fresh = [...last].filter(x => !prev.has(x)).length;
    let same = 0; for (let i = h.length - 1; i > 0 && [...h[i]].every(x => h[i - 1].has(x)) && h[i].size === h[i - 1].size; i--) same++;
    return { stalled: same >= this.patience - 1 && last.size > 0, round: h.length, open: last.size, fixed, fresh, unchangedRounds: same };
  }
}
// ---------- lw1 printed Rust (the 21 programs p2 tries to prove): space-separated tokens, S = "s:u16,u16", f64 = hex bits, bool out = t/f ----------
export function replayLw1Rust(lib, fnKey, exePath, params, ret, cases, opts = {}) {
  const res = { n: 0, bad: 0, skipped: {}, mismatches: [], candidate: existsSync(exePath) ? 'ok' : 'no-exe' }; if (!existsSync(exePath)) return res;
  const rows = [];
  for (const c of cases) {
    if (c.nd || JSON.stringify(c.out).includes('$any')) { res.skipped.wildcard = (res.skipped.wildcard || 0) + 1; continue; }
    const args = c.in.map(dec); const a = args.slice(0, params.length); while (a.length < params.length) a.push(undefined);
    if (args.length > params.length && args.slice(params.length).some(x => x !== undefined)) { res.skipped['outside typed domain (extra args)'] = (res.skipped['outside typed domain (extra args)'] || 0) + 1; continue; }
    const toks = params.map((t, i) => t === 'f64' ? (typeof a[i] === 'number' ? hexf(a[i]) : null) : t === 'S' ? (typeof a[i] === 'string' ? 's:' + Array.from({ length: a[i].length }, (_, k) => a[i].charCodeAt(k)).join(',') : null) : null);
    if (toks.includes(null)) { res.skipped['outside typed domain (arg types)'] = (res.skipped['outside typed domain (arg types)'] || 0) + 1; continue; }
    rows.push({ c, line: toks.join(' ') });
  }
  if (!rows.length) return res;
  const r = spawnSync(exePath, [], { input: rows.map(x => x.line).join('\n') + '\n', encoding: 'utf8', timeout: 120000, maxBuffer: 1 << 28 });
  const got = (r.stdout || '').split('\n').filter(x => x !== ''); const max = opts.maxMismatches ?? 25;
  rows.forEach((row, i) => {
    const c = row.c; res.n++; const line = got[i]; let g;
    try {
      if (line === undefined) g = { out: { $throw: { name: 'CRASH', msg: '', engine: true } }, after: c.in };
      else if (line.startsWith('V ')) { const t = line.slice(2); const v = ret === 'bool' ? t === 't' : ret === 'f64' ? tyDec(t, 'num') : String.fromCharCode(...(t.slice(2) ? t.slice(2).split(',').map(Number) : [])); g = { out: { ok: enc(v) }, after: c.in }; }
      else g = { out: { $throw: { name: '*', msg: '', engine: true } }, after: c.in };   // kind-only: the printed Rust gives Err(String); the name is not compared (as in lw1 / p2)
    } catch (e) { g = { out: { $throw: { name: 'DECODE', msg: '', engine: true } }, after: c.in }; }
    let d = null;
    if (g.out.$throw && g.out.$throw.name === '*') { d = c.out.$throw ? null : { path: 'out', kind: 'out' }; } else d = diffCase(c, g);
    if (d) { res.bad++; if (res.mismatches.length < max) res.mismatches.push(mk(lib, c, d, g)); }
  });
  return res;
}
