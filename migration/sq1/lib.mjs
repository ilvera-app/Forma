// sq1/lib.mjs: call-sequence core. JS runner (pinned, fresh module per sequence), Rust runner (sq1/rust exe), generator, shrinker.
import { PIN, reseed, protoCheckAndRestore } from '../cp1/lib/pins.mjs';
import { makeRealLoader, callReal } from '../lw1/ts/harness.mjs';
import { enc, dec, isEngineErr } from '../cp1/lib/codec.mjs';
import { encToSrc1 } from '../e2e/js/replay.mjs';
import { readFileSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
export const AI = (process.env.FORMA_MIGRATION_ROOT + '');
export const EXE = AI + '/sq1/rust/target/release/sq1_seq.exe';
const TABLE = JSON.parse(readFileSync(AI + '/rb1/out/table_final.json', 'utf8'));
const PUB = existsSync(AI + '/sq1/out/public.json') ? JSON.parse(readFileSync(AI + '/sq1/out/public.json', 'utf8')) : {};
// ---------- library metadata
export function libMeta(lib) {
  const rows = TABLE.filter(r => r.lib === lib);
  const text = readFileSync(AI + '/cp1/rec/' + lib + '.cases.jsonl', 'utf8').split('\n').filter(Boolean);
  const byFn = new Map();
  for (let i = 1; i < text.length; i++) { const c = JSON.parse(text[i]); (byFn.get(c.fn) || byFn.set(c.fn, []).get(c.fn)).push(c); }
  const fns = rows.map(r => ({ key: r.file + '::' + r.name, file: path.join(AI, 'rb1/repos', lib, 'package', r.file).replace(/\\/g, '/'), name: r.name, pub: r.public === true || r.public === 'True' || (PUB[lib] || []).includes(r.file + '::' + r.name) }));
  return { lib, fns, byFn };
}
// ---------- value kinds
export const kindOf = (v) => v === null ? 'null' : Array.isArray(v) ? 'array' : (v instanceof Date) ? 'date' : typeof v;
const hasBadLoose = (w) => { const s = JSON.stringify(w); return s.includes('"$f"') || s.includes('"$any"') || s.includes('"$cyc"') || s.includes('"$sym"'); };
const hasBad = (w) => { const s = JSON.stringify(w); return s.includes('"$f"') || s.includes('"$b"') || s.includes('"$any"') || s.includes('"$sp"') || s.includes('"$h"') || s.includes('"$p"') || s.includes('"$cyc"') || s.includes('"$sym"') || s.includes('"$m"') || s.includes('"$set"') || s.includes('"$t"') || s.includes('"$box"'); };
export function pools(meta, keys, loose = false) {
  const P = {};
  for (const k of keys) {
    const cs = (meta.byFn.get(k) || []).filter(c => !c.nd && !(loose ? hasBadLoose : hasBad)(c.in));
    const good = cs.filter(c => !c.out.$throw);
    const posKinds = [];
    for (const c of good) c.in.forEach((w, i) => { (posKinds[i] = posKinds[i] || new Set()).add(kindOf(dec(w))); });
    const nargs = Math.max(0, ...good.map(c => c.in.length));
    P[k] = { all: cs, good, posKinds, nargs };
  }
  return P;
}
// ---------- RNG
export function rng(seed) { let s = seed >>> 0 || 1; const r = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; return { r, int: (n) => Math.floor(r() * n), pick: (a) => a[Math.floor(r() * a.length)] }; }
// ---------- JS run of one sequence. steps: [{fn, args:[{v:wire}|{r:[s,which,ai],p:[keys]}]}]
export function runJs(meta, steps, pass = 'A') {
  PIN.now = pass === 'A' ? 1700000000000 : 1700000000000 + 86400123; PIN.seed = pass === 'A' ? 123456789 : 987654321; reseed();
  const L = makeRealLoader(); const fmeta = new Map(meta.fns.map(f => [f.key, f]));
  const outs = [], argss = [], res = [];
  for (let si = 0; si < steps.length; si++) {
    const st = steps[si]; const fm = fmeta.get(st.fn);
    let f; try { f = L.get(fm.file, fm.name); } catch (e) { res.push({ hang: 'load' }); break; }
    const args = st.args.map(sp => {
      if ('v' in sp) return dec(sp.v);
      const [s, which, ai] = sp.r; let v = which === 0 ? outs[s] : argss[s][ai];
      for (const k of sp.p || []) { try { v = v == null ? undefined : v[k]; } catch { v = undefined; } }
      return v;
    });
    let inSnap; try { inSnap = enc(args); } catch { res.push({ hang: 'enc' }); break; }
    const r = callReal(f, args); protoCheckAndRestore();
    if (r.hang) { res.push({ hang: 'timeout' }); break; }
    let out;
    if ('e' in r) { const e = r.e; const name = e && e.name ? String(e.name) : typeof e; const msg = e && e.message !== undefined ? String(e.message) : String(e); out = { $throw: { name, msg, engine: isEngineErr(name, msg) } }; }
    else { try { out = { ok: enc(r.v) }; } catch { res.push({ hang: 'enc' }); break; } }
    let after; try { after = enc(args); } catch { res.push({ hang: 'enc' }); break; }
    res.push({ out, after, inSnap, live: 'e' in r ? undefined : r.v });
    outs.push('e' in r ? undefined : r.v); argss.push(args);
  }
  return { res, outs, argss };
}
// run pass A and B; return the prefix that is deterministic and finished
export function runJsStable(meta, steps) {
  const A = runJs(meta, steps, 'A'); const B = runJs(meta, steps, 'B');
  let n = 0; let why = 'all';
  for (; n < A.res.length; n++) {
    const a = A.res[n], b = B.res[n];
    if (a.hang) { why = 'js-hang:' + a.hang; break; }
    if (!b || b.hang || JSON.stringify([a.out, a.after]) !== JSON.stringify([b.out, b.after])) { why = 'nondeterministic'; break; }
  }
  return { n, why, A };
}
// ---------- to the Rust wire
const lossy = (w) => { const s = JSON.stringify(w); if (s.includes('"$sp"') || s.includes('"$len"')) throw new Error('lossy: huge sparse array'); return w; };
const outWire = (o) => o.$throw ? { throw: { e: [o.$throw.name, o.$throw.msg] } } : encToSrc1(o.ok);
export function toRustLine(lib, form, steps, res, n) {
  // returns {line, n} with n = number of steps the Rust side can take (stops at the first unrepresentable value)
  const S = [], W = [];
  for (let i = 0; i < n; i++) {
    try {
      const args = steps[i].args.map(sp => 'v' in sp ? { v: encToSrc1(lossy(sp.v)) } : (sp.p ? { r: sp.r, p: sp.p } : { r: sp.r }));
      const w = { out: outWire(lossy(res[i].out)), after: encToSrc1(lossy(res[i].after)) };
      S.push({ fn: steps[i].fn, args }); W.push(w);
    } catch (e) { n = i; break; }
  }
  return { line: JSON.stringify({ lib, form, steps: S, want: W }), n: S.length };
}
// ---------- Rust batch run: lines -> parsed results (handles a hang/crash of the whole exe by restarting after the bad line)
export function runRust(lines, timeoutMs = 60000) {
  const out = []; let start = 0;
  while (start < lines.length) {
    const r = spawnSync(EXE, [], { input: lines.slice(start).join('\n') + '\n', encoding: 'utf8', timeout: timeoutMs, maxBuffer: 1 << 28, windowsHide: true });
    const got = (r.stdout || '').split('\n').filter(l => l.startsWith('R\t'));
    for (const g of got) out.push(parseR(g));
    start += got.length;
    if (start < lines.length && got.length < lines.length - (start - got.length)) { out.push({ status: 'rust-hang-or-abort', step: -1, detail: (r.error ? String(r.error.code) : '') + ' ' + String(r.stderr || '').slice(0, 200) }); start++; }
  }
  return out;
}
function parseR(l) {
  const p = l.split('\t'); const status = p[1]; const step = +p[2];
  if (status === 'diff') return { status, step, fn: p[3], kind: p[4], want: p[5].slice(5), got: p[6].slice(4), wantAfter: p[7].slice(10), gotAfter: p[8].slice(9) };
  return { status, step, detail: p.slice(3).join('\t') };
}
// ---------- generator
export function genSeq(R, meta, P, keys, minLen = 2, maxLen = 20) {
  const len = minLen + R.int(maxLen - minLen + 1); const steps = [];
  const avail = [];   // {s, which, ai, p, kind}  values made by earlier steps (filled after running the prefix)
  return { len, steps, avail };
}
// value candidates made by earlier steps: outputs (and parts, depth 2) and objects passed in (they may have been changed)
export function harvest(si, out, args, avail) {
  const add = (v, base, p, d) => {
    let k; try { k = kindOf(v); } catch { return; }
    if (k === 'function' || k === 'symbol' || k === 'bigint') return;
    avail.push({ ...base, p: p.length ? p.slice() : undefined, kind: k });
    if (d >= 2 || v == null || typeof v !== 'object') return;
    let ks; try { ks = Array.isArray(v) ? v.map((_, i) => i).slice(0, 6) : Object.keys(v).slice(0, 8); } catch { return; }
    for (const kk of ks) { let x; try { x = v[kk]; } catch { continue; } add(x, base, [...p, kk], d + 1); }
  };
  if (out !== undefined) add(out, { r: [si, 0, 0] }, [], 0);
  args.forEach((a, i) => { if (a && typeof a === 'object') avail.push({ r: [si, 1, i], kind: kindOf(a) }); });
}
// build a sequence step by step, running the JS prefix to know which values exist (one JS pass per added step is too slow: we run once at the end, and
// harvest from a single incremental run instead)
export function buildSeq(R, meta, P, keys, opts = {}) {
  const len = (opts.minLen ?? 2) + R.int((opts.maxLen ?? 20) - (opts.minLen ?? 2) + 1);
  PIN.now = 1700000000000; PIN.seed = 123456789; reseed();
  const L = makeRealLoader(); const fmeta = new Map(meta.fns.map(f => [f.key, f]));
  const steps = [], avail = [], outs = [], argss = [];
  for (let si = 0; si < len; si++) {
    const k = R.pick(keys); const pk = P[k]; if (!pk.all.length) continue;
    let args;
    const base = (R.r() < 0.8 && pk.good.length ? R.pick(pk.good) : R.pick(pk.all)).in;
    args = base.map((w, i) => {
      if (R.r() < (opts.refRate ?? 0.55)) {
        const want = pk.posKinds[i]; const c = avail.filter(a => !want || want.has(a.kind));
        if (c.length) { const a = R.pick(c); return a.p ? { r: a.r, p: a.p } : { r: a.r }; }
      }
      return { v: w };
    });
    const st = { fn: k, args }; steps.push(st);
    // run this step now (same semantics as runJs) to harvest new values
    const fm = fmeta.get(k); const f = L.get(fm.file, fm.name);
    const vals = args.map(sp => { if ('v' in sp) return dec(sp.v); const [s, w, ai] = sp.r; let v = w === 0 ? outs[s] : argss[s][ai]; for (const kk of sp.p || []) { try { v = v == null ? undefined : v[kk]; } catch { v = undefined; } } return v; });
    const r = callReal(f, vals); protoCheckAndRestore();
    if (r.hang) { steps.pop(); break; }
    const ov = 'e' in r ? undefined : r.v; outs.push(ov); argss.push(vals);
    harvest(steps.length - 1, ov, vals, avail);
  }
  return steps;
}
// ---------- one full check: JS twice, Rust once. returns {n, why, rust}
export function checkSeq(meta, steps, form = 'dyn', rustOn = true) {
  const J = runJsStable(meta, steps);
  if (J.n < 1) return { n: 0, why: J.why, js: J.A };
  const { line, n } = toRustLine(meta.lib, form, steps, J.A.res, J.n);
  if (!rustOn || n < 1) return { n, why: n < J.n ? 'unrepresentable' : J.why, js: J.A, line };
  const rr = runRust([line])[0];
  return { n, why: n < J.n ? 'unrepresentable' : J.why, js: J.A, line, rust: rr };
}
// ---------- shrink: inline references by the JS value they had at call time, drop steps, keep "still differs" (same fn + kind)
export function inlineStep(steps, js, j) {
  // remove step j; every ref to step j becomes the literal value it had when it was passed
  const out = [];
  for (let i = 0; i < steps.length; i++) {
    if (i === j) continue;
    const args = steps[i].args.map((sp, ai) => {
      if ('v' in sp) return sp;
      if (sp.r[0] === j) return { v: js.res[i].inSnap[ai] };
      const r = sp.r.slice(); if (r[0] > j) r[0]--; return sp.p ? { r, p: sp.p } : { r };
    });
    out.push({ fn: steps[i].fn, args });
  }
  return out;
}
export function shrink(meta, steps, form, target, budget = 300) {
  // target: {fn, kind}. steps: failing sequence. Returns {steps, checks}
  let cur = steps.slice(0, target.step + 1); let checks = 0;
  let curJs = runJs(meta, cur, 'A');
  const fails = (s) => { checks++; const c = checkSeq(meta, s, form); return c.rust && c.rust.status === 'diff' && c.rust.fn === target.fn && c.rust.kind === target.kind ? c : null; };
  let changed = true;
  while (changed && checks < budget) {
    changed = false;
    for (let j = cur.length - 2; j >= 0 && checks < budget; j--) {
      const cand = inlineStep(cur, curJs, j); const c = fails(cand);
      if (c) { cur = cand.slice(0, c.rust.step + 1); curJs = runJs(meta, cur, 'A'); changed = true; break; }
    }
    // also try: inline refs of the LAST step only (keep earlier steps, but give literal args)
  }
  // last step literal test: is it a 1-call bug on a new input?
  const last = cur[cur.length - 1]; const lit = { fn: last.fn, args: last.args.map((sp, ai) => 'v' in sp ? sp : { v: curJs.res[cur.length - 1].inSnap[ai] }) };
  const one = fails([lit]);
  return { steps: cur, checks, oneCall: !!one, lit, js: curJs };
}
