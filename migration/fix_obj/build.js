'use strict';
// The builder: sees ONLY examples {env: {param: value}, out}. Bottom-up enumeration with split rules for records, optional values, lists.
const L = require('./lang.js'); const { tk, isL, isR, isD, isO, same, OPS, hasOwn } = L;
const N = 'num', S = 'str', B = 'bool';
function ser(v) {
  if (typeof v === 'number') return Object.is(v, -0) ? 'n-0' : 'n' + String(v);
  if (typeof v === 'string') return 's' + JSON.stringify(v);
  if (v === undefined) return 'u'; if (typeof v === 'boolean') return v ? 'T' : 'F';
  if (Array.isArray(v)) return '[' + v.map(ser).join(',') + ']';
  return '{' + Object.keys(v).sort().map(k => JSON.stringify(k) + ':' + ser(v[k])).join(',') + '}';
}
function H(s) { let h1 = 0x811c9dc5, h2 = 5381; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); h1 = Math.imul(h1 ^ c, 16777619); h2 = Math.imul(h2, 33) ^ c; } return (h1 >>> 0).toString(36) + (h2 >>> 0).toString(36) + s.length; }
const vkeyOf = vals => vals.map(ser).join('|');
const STATS = { cands: 0 };
const UNARY = ['neg', 'floor', 'abs', 'round', 'tostr', 'tonum', 'not', 'slen', 'upper', 'lower', 'trim', 'llen', 'reverse', 'isundef', 'dkeys'];
const BINARY = ['add', 'sub', 'mul', 'div', 'mod', 'min', 'max', 'lt', 'le', 'eq', 'and', 'or', 'cat', 'includes', 'startsWith', 'endsWith', 'sindex', 'split', 'join', 'repeat', 'slice1', 'lslice1', 'lat', 'lcat', 'lincl', 'lindex', 'dflt', 'dget', 'dhas'];
const TERN = ['if', 'slice', 'padStart', 'lslice'];
// opts: {maxSize, consts:{num:[],str:[]}, lambda:bool, cap, deadline, target:{type,vals}|null, lamMax}
function enumerate(vars, nEx, opts) {
  const pools = []; const seen = new Set(); const sigMemo = new Map();
  const maxSize = opts.maxSize; let found = null;
  const targetKey = opts.target ? tk(opts.target.type) + '#' + H(vkeyOf(opts.target.vals)) : null;
  const lamBySize = []; let lamCount = 0;
  const listsDone = new Set();
  let tick = 0; const ABORT = {};
  function add(size, e, t, vals) {
    if (seen.size > Math.min(opts.cap || 150000, Math.floor(2.5e6 / nEx)) || ((++tick & 1023) === 0 && Date.now() > opts.deadline)) throw ABORT;
    const tkey = tk(t); const k = tkey + '#' + H(vkeyOf(vals));
    if (seen.has(k)) return false; seen.add(k);
    if (!pools[size]) pools[size] = new Map();
    if (!pools[size].has(tkey)) pools[size].set(tkey, []);
    pools[size].get(tkey).push({ e, t, v: vals, size });
    if (targetKey && k === targetKey && !found) found = { e, size };
    return true;
  }
  const sig = (name, ts) => { const key = name + '|' + ts.map(tk).join('|'); if (sigMemo.has(key)) return sigMemo.get(key); const r = OPS[name].sig(ts); sigMemo.set(key, r); return r; };
  for (const v of vars) add(1, ['var', v.name], v.type, v.vals);
  for (const c of opts.consts.num) add(1, ['lit', c], N, Array(nEx).fill(c));
  for (const c of opts.consts.str) add(1, ['lit', c], S, Array(nEx).fill(c));
  add(1, ['lit', true], B, Array(nEx).fill(true)); add(1, ['lit', false], B, Array(nEx).fill(false));
  const t0 = Date.now();
  const applyFields = (size) => {
    const src = pools[size - 1]; if (!src) return;
    for (const [tkey, arr] of src) for (const term of arr) {
      const t = term.t;
      if (isR(t)) for (const f of Object.keys(t.r)) { const vals = term.v.map(r => r[f]); add(size, ['get', term.e, f], t.r[f], vals); if (isO(t.r[f]) || true) { /* has only for optional */ }
        if (isO(t.r[f])) add(size, ['has', term.e, f], B, term.v.map(r => hasOwn(r, f))); }
      if (isO(t) && isR(t.o)) for (const f of Object.keys(t.o.r)) { const ft = t.o.r[f]; const rt = isO(ft) ? ft : { o: ft }; add(size, ['getq', term.e, f], rt, term.v.map(r => r === undefined ? undefined : r[f])); }
    }
  };
  const run1 = (name, size) => {
    const src = pools[size - 1]; if (!src) return; const o = OPS[name];
    for (const [tkey, arr] of src) { const rt = sig(name, [arr[0].t]); if (!rt) continue;
      for (const a of arr) { const vals = new Array(nEx); let ok = true; for (let i = 0; i < nEx && ok; i++) { try { vals[i] = o.f(a.v[i]); } catch (x) { ok = false; } } STATS.cands++; if (ok) add(size, [name, a.e], rt, vals); } }
  };
  const run2 = (name, size) => {
    const o = OPS[name];
    for (let sa = 1; sa <= size - 2; sa++) { const sb = size - 1 - sa; const A = pools[sa], Bp = pools[sb]; if (!A || !Bp) continue;
      for (const [ka, aa] of A) for (const [kb, bb] of Bp) { const rt = sig(name, [aa[0].t, bb[0].t]); if (!rt) continue;
        for (const a of aa) for (const b of bb) {
          if (['add', 'mul', 'min', 'max', 'eq', 'and', 'or'].includes(name) && ser(a.e) > ser(b.e)) continue;
          const vals = new Array(nEx); let ok = true; for (let i = 0; i < nEx && ok; i++) { try { vals[i] = o.f(a.v[i], b.v[i]); } catch (x) { ok = false; } }
          STATS.cands++; if (ok) add(size, [name, a.e, b.e], rt, vals); }
      } }
  };
  const run3 = (name, size) => {
    const o = OPS[name];
    for (let sa = 1; sa <= size - 3; sa++) for (let sb = 1; sa + sb <= size - 2; sb++) { const sc = size - 1 - sa - sb; const A = pools[sa], Bp = pools[sb], C = pools[sc]; if (!A || !Bp || !C) continue;
      for (const [ka, aa] of A) for (const [kb, bb] of Bp) for (const [kc, cc] of C) { const rt = sig(name, [aa[0].t, bb[0].t, cc[0].t]); if (!rt) continue;
        for (const a of aa) for (const b of bb) for (const c of cc) {
          const vals = new Array(nEx); let ok = true; for (let i = 0; i < nEx && ok; i++) { try { vals[i] = o.f(a.v[i], b.v[i], c.v[i]); } catch (x) { ok = false; } }
          STATS.cands++; if (ok) add(size, [name, a.e, b.e, c.e], rt, vals); }
      } }
  };
  function lambdaFor(term) {
    const E = term.t.l; const offs = []; let tot = 0; for (let i = 0; i < nEx; i++) { offs.push(tot); tot += term.v[i].length; }
    if (tot === 0 || tot > 300) return;
    const x = 'x_' + (opts.lamDepth || 0);
    const bvars = vars.map(v => ({ name: v.name, type: v.type, vals: [].concat(...v.vals.map((val, i) => Array(term.v[i].length).fill(val))) }));
    bvars.push({ name: x, type: E, vals: [].concat(...term.v) });
    const sub = enumerate(bvars, tot, { maxSize: opts.lamMax || 4, consts: opts.consts, lambda: false, cap: 5000, deadline: Math.min(opts.deadline, Date.now() + 2000), target: null });
    for (let sb = 1; sb < sub.pools.length; sb++) { if (!sub.pools[sb]) continue; const tsize = 1 + term.size + sb; if (tsize > maxSize) continue;
      for (const [tkey, arr] of sub.pools[sb]) for (const b of arr) {
        const slice = i => b.v.slice(offs[i], offs[i] + term.v[i].length);
        const mk = (name, t, f) => { if (lamCount > 15000) return; lamCount++; const vals = []; for (let i = 0; i < nEx; i++) vals.push(f(slice(i), term.v[i])); (lamBySize[tsize] = lamBySize[tsize] || []).push([[name, term.e, x, b.e], t, vals]); };
        mk('map', { l: b.t }, (bs) => bs);
        if (b.t === B) { mk('filter', term.t, (bs, el) => el.filter((_, j) => bs[j])); mk('some', B, bs => bs.some(Boolean)); mk('every', B, bs => bs.every(Boolean)); mk('find', { o: E }, (bs, el) => { for (let j = 0; j < el.length; j++) if (bs[j]) return el[j]; return undefined; }); }
      } }
  }
  try {
  if (opts.lambda && pools[1]) for (const [tkey, arr] of pools[1]) for (const term of arr) if (isL(term.t) && !listsDone.has(ser(term.e))) { listsDone.add(ser(term.e)); lambdaFor(term); }
  for (let size = 2; size <= maxSize && !found; size++) {
    if (Date.now() > opts.deadline || STATS.cands > opts.cap) break;
    applyFields(size);
    if (lamBySize[size]) for (const [e, t, vals] of lamBySize[size]) add(size, e, t, vals);
    for (const n of UNARY) run1(n, size);
    for (const n of BINARY) { run2(n, size); if (found) break; }
    if (!found) for (const n of TERN) { run3(n, size); }
    if (opts.lambda) for (let s2 = 1; s2 <= Math.min(size, 3); s2++) if (pools[s2]) for (const [tkey, arr] of pools[s2]) for (const term of arr) if (isL(term.t) && term.size === size && !listsDone.has(ser(term.e))) { listsDone.add(ser(term.e)); lambdaFor(term); }
  }
  } catch (x) { if (x !== ABORT) throw x; }
  return { pools, found };
}
// ---- constants (derived from examples only) ----
function numConsts(exs, vars) {
  const s = new Set([0, 1, 2, -1, 10, 100]);
  const outs = new Set(); const walk = v => { if (typeof v === 'number') outs.add(v); else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
  for (const e of exs) walk(e.out); if (outs.size <= 8) for (const v of outs) s.add(v);
  return [...s];
}
function strConsts(exs) {
  const s = new Set(['', ' ', ',', '-', '/', '.']);
  const outs = []; const walk = v => { if (typeof v === 'string') outs.push(v); else if (Array.isArray(v)) v.forEach(walk); else if (v && typeof v === 'object') Object.values(v).forEach(walk); };
  for (const e of exs) walk(e.out);
  const uniq = [...new Set(outs)]; if (uniq.length <= 4) uniq.forEach(x => s.add(x));
  if (outs.length) { let p = outs[0]; for (const o of outs) { while (!o.startsWith(p)) p = p.slice(0, -1); } if (p.length && p.length <= 8) s.add(p);
    let q = outs[0]; for (const o of outs) { while (!o.endsWith(q)) q = q.slice(1); } if (q.length && q.length <= 8) s.add(q);
    const cnt = {}; for (const o of outs) for (const m of new Set(o.match(/[^A-Za-z0-9]+/g) || [])) cnt[m] = (cnt[m] || 0) + 1; for (const [m, c] of Object.entries(cnt)) if (c >= outs.length * 0.4 && m.length <= 4) s.add(m); }
  return [...s];
}
function boolStrConsts(exs, vars) { // for yes/no wishes: common prefix / suffix of the strings of the "yes" cases
  const s = new Set(); for (const e of exs) if (e.out !== true) { } const yes = exs.filter(e => e.out === true);
  if (yes.length >= 2) for (const v of vars) if (v.type === S) { const vs = yes.map(e => e.env[v.name]).filter(x => typeof x === 'string'); if (vs.length < 2) continue; let p = vs[0]; for (const o of vs) while (!o.startsWith(p)) p = p.slice(0, -1); if (p.length && p.length <= 8) s.add(p); let q = vs[0]; for (const o of vs) while (!o.endsWith(q)) q = q.slice(1); if (q.length && q.length <= 8) s.add(q); }
  return [...s];
}
// ---- solve ----
function mkVars(varTypes, exs) { return Object.keys(varTypes).map(name => ({ name, type: varTypes[name], vals: exs.map(e => e.env[name]) })); }
const present = (o, k) => hasOwn(o, k);
function solve(varTypes, exs, outT, ctx) {
  ctx = ctx || { deadline: Date.now() + 20000, depth: 0, cap: 70000, maxSize: 7, lamDepth: 0 };
  if (Date.now() > ctx.deadline || ctx.depth > 5) return null;
  if (exs.length === 0) return defaultExpr(outT);
  const vars = mkVars(varTypes, exs); const vals = exs.map(e => e.out);
  // 1. a constant output
  // 2. record output: split by field presence / with-base / field by field
  if (isR(outT)) {
    const r = solveRec(varTypes, exs, outT, ctx); if (r) return r;
  }
  const consts = { num: numConsts(exs, vars), str: [...new Set([...strConsts(exs), ...boolStrConsts(exs, vars)])] };
  const lm = ctx.lamDepth === 0;
  const res = enumerate(vars, exs.length, { maxSize: ctx.maxSize, consts, lambda: lm, cap: ctx.cap, deadline: Math.min(ctx.deadline, Date.now() + (ctx.perEnum || 8000)), target: { type: outT, vals }, lamMax: 4, lamDepth: ctx.lamDepth });
  if (res.found) return res.found.e;
  const c2 = { ...ctx, depth: ctx.depth + 1 };
  if (outT === S || isL(outT)) { // cat / lcat split: strip a known prefix or suffix, ask for the rest
    const isS = outT === S; const cats = []; 
    for (let s = 1; s <= 4; s++) if (res.pools[s]) for (const [k, arr] of res.pools[s]) for (const t of arr) if (tk(t.t) === tk(outT)) cats.push(t);
    const cov = (t, pre) => { let n = 0; for (let i = 0; i < exs.length; i++) { const o = exs[i].out, a = t.v[i]; if (isS ? (pre ? o.startsWith(a) : o.endsWith(a)) : (pre ? a.length <= o.length && a.every((x, j) => same(x, o[j])) : a.length <= o.length && a.every((x, j) => same(x, o[o.length - a.length + j])))) n += a.length; else return -1; } return n; };
    for (const pre of [true, false]) {
      const sc = cats.map(t => [cov(t, pre), t]).filter(x => x[0] > 0).sort((a, b) => b[0] - a[0] || a[1].size - b[1].size).slice(0, 5);
      for (const [n, t] of sc) {
        const rest = exs.map((e, i) => ({ env: e.env, out: isS ? (pre ? e.out.slice(t.v[i].length) : e.out.slice(0, e.out.length - t.v[i].length)) : (pre ? e.out.slice(t.v[i].length) : e.out.slice(0, e.out.length - t.v[i].length)) }));
        const sub = solve(varTypes, rest, outT, { ...c2, maxSize: Math.max(4, ctx.maxSize - 1), deadline: Math.min(ctx.deadline, Date.now() + 8000) });
        if (sub) return isS ? (pre ? ['cat', t.e, sub] : ['cat', sub, t.e]) : (pre ? ['lcat', t.e, sub] : ['lcat', sub, t.e]);
      }
    }
  }
  if (isO(outT)) { // presence split
    const def = exs.filter(e => e.out !== undefined), und = exs.length - def.length;
    if (def.length && und) {
      const p = solve(varTypes, exs.map(e => ({ env: e.env, out: e.out !== undefined })), B, c2); if (!p) return null;
      const v = solve(varTypes, def.map(e => ({ env: e.env, out: e.out })), outT.o, c2); if (!v) return null;
      return ['if', p, v, ['undef', outT.o]];
    }
  }
  if (isL(outT)) {
    // map split / filter split over a list term
    const cand = listTerms(res.pools, vars);
    for (const lt of cand) {
      const lens = exs.map(e => e.out.length), ins = lt.v.map(l => l.length);
      const E = lt.t.l;
      if (lens.every((n, i) => n === ins[i]) && ins.some(n => n > 0)) {
        const flat = flatten(exs, lt, (e, x, j) => ({ ...e.env, ['x_' + ctx.lamDepth]: x }), (e, j) => e.out[j]);
        const body = solve({ ...varTypes, ['x_' + ctx.lamDepth]: E }, flat, outT.l, { ...c2, lamDepth: ctx.lamDepth + 1, deadline: Math.min(ctx.deadline, Date.now() + 8000) });
        if (body) return ['map', lt.e, 'x_' + ctx.lamDepth, body];
      }
      if (tk(E) === tk(outT.l)) {
        const flags = exs.map((e, i) => subseqFlags(lt.v[i], e.out)); if (flags.every(f => f)) {
          const flat = []; exs.forEach((e, i) => lt.v[i].forEach((x, j) => { if (flags[i][j] !== null) flat.push({ env: { ...e.env, ['x_' + ctx.lamDepth]: x }, out: flags[i][j] }); }));
          if (flat.length && flat.some(f => f.out) && flat.some(f => !f.out)) { const body = solve({ ...varTypes, ['x_' + ctx.lamDepth]: E }, flat, B, { ...c2, lamDepth: ctx.lamDepth + 1, deadline: Math.min(ctx.deadline, Date.now() + 8000) }); if (body) return ['filter', lt.e, 'x_' + ctx.lamDepth, body]; }
        }
      }
    }
  }
  return null;
}
function listTerms(pools, vars) { const out = []; for (let s = 1; s <= 3; s++) if (pools[s]) for (const [k, arr] of pools[s]) for (const t of arr) if (isL(t.t)) out.push(t); return out.slice(0, 12); }
function flatten(exs, lt, envf, outf) { const flat = []; exs.forEach((e, i) => lt.v[i].forEach((x, j) => flat.push({ env: envf(e, x, j), out: outf(e, j) }))); return flat; }
function subseqFlags(inp, out) { // flags per input element (true kept / false dropped / null ambiguous)
  let j = 0; const flags = []; for (let i = 0; i < inp.length; i++) { if (j < out.length && same(inp[i], out[j])) { flags.push(true); j++; } else flags.push(false); }
  if (j !== out.length) return null;
  const byVal = new Map(); inp.forEach((x, i) => { const k = ser(x); if (!byVal.has(k)) byVal.set(k, new Set()); byVal.get(k).add(flags[i]); });
  return flags.map((f, i) => byVal.get(ser(inp[i])).size > 1 ? null : f);
}
function defaultExpr(t) { return t === N ? ['lit', 0] : t === S ? ['lit', ''] : t === B ? ['lit', false] : isO(t) ? ['undef', t.o] : isL(t) ? ['list', t.l] : isR(t) ? ['rec', Object.entries(t.r).map(([f, ft]) => [f, defaultExpr(ft)])] : null; }
function solveRec(varTypes, exs, outT, ctx) {
  const c2 = { ...ctx, depth: ctx.depth + 1 };
  const keys = Object.keys(outT.r);
  // a key whose presence varies: split on a yes/no wish for its presence
  for (const k of keys) { const pres = exs.map(e => hasOwn(e.out, k)); if (pres.some(x => x) && pres.some(x => !x)) {
    const p = solve(varTypes, exs.map((e, i) => ({ env: e.env, out: pres[i] })), B, c2); if (!p) return null;
    const yes = solve(varTypes, exs.filter((e, i) => pres[i]), outT, c2); const noT = { r: { ...outT.r } }; delete noT.r[k];
    const no = solve(varTypes, exs.filter((e, i) => !pres[i]).map(e => e), { r: noT.r }, c2); if (!yes || !no) return null; return ['if', p, yes, no]; } }
  // base record with a few changed fields ("with" idea)
  const baseCands = Object.keys(varTypes).filter(n => isR(varTypes[n]));
  let best = null;
  for (const bn of baseCands) { const bt = varTypes[bn];
    const allKeys = new Set([...Object.keys(bt.r), ...keys]); const changed = [];
    for (const k of allKeys) { const unch = exs.every(e => hasOwn(e.out, k) === hasOwn(e.env[bn], k) && (!hasOwn(e.out, k) || same(e.out[k], e.env[bn][k]))); if (!unch) changed.push(k); }
    const unchangedN = allKeys.size - changed.length;
    if (unchangedN > 0 && (!best || changed.length < best.changed.length)) best = { bn, changed };
  }
  if (best && best.changed.length < keys.length) {
    let e = ['var', best.bn]; const bt = varTypes[best.bn];
    for (const k of best.changed) {
      if (exs.every(x => !hasOwn(x.out, k))) { if (hasOwn(bt.r, k)) e = ['without', e, k]; continue; }
      const ft = outT.r[k]; const sub = solve(varTypes, exs.map(x => ({ env: x.env, out: x.out[k] })), ft, c2); if (!sub) return null; e = ['with', e, k, sub];
    }
    return e;
  }
  const fields = []; for (const k of keys) { if (exs.every(x => !hasOwn(x.out, k))) continue; const sub = solve(varTypes, exs.map(x => ({ env: x.env, out: x.out[k] })), outT.r[k], c2); if (!sub) return null; fields.push([k, sub]); }
  return ['rec', fields];
}
module.exports = { solve, enumerate, ser, STATS };
