'use strict';
// READ (run original in node on typed inputs) -> BUILD (builder sees only examples) -> refine by asking the old function -> CHECK (fresh + edge inputs).
const L = require('./lang.js'); const { same, genVal, rng, tk, isL, isR, isO, isD } = L;
const { solve, STATS, ser } = require('./build.js');
const funcs = require('./funcs.js');
const fs = require('fs');
const only = process.argv[2] ? new Set(process.argv[2].split(',')) : null;
const NEX = +process.env.NEX || 40;
function callOrig(f, args) { try { return { ok: f(...args) }; } catch (e) { return { err: e && e.constructor && e.constructor.name }; } }
// ---- probes: change one leaf of a base input to a value near the candidate's literals or an edge value ----
function literals(e, acc = { n: new Set(), s: new Set() }) { if (!Array.isArray(e)) return acc; if (e[0] === 'lit') { if (typeof e[1] === 'number') acc.n.add(e[1]); else if (typeof e[1] === 'string') acc.s.add(e[1]); return acc; } for (const x of e.slice(1)) if (Array.isArray(x)) { if (Array.isArray(x[0])) x.forEach(y => literals(y[1] || y, acc)); else literals(x, acc); } return acc; }
function nextUp(x) { const b = new Float64Array([x]); const i = new BigInt64Array(b.buffer); if (x === 0) return 5e-324; i[0] += x > 0 ? 1n : -1n; return b[0]; }
function leaves(v, path = [], out = []) { if (v === undefined || typeof v === 'number' || typeof v === 'string' || typeof v === 'boolean') out.push(path); else if (Array.isArray(v)) v.forEach((x, i) => leaves(x, [...path, i], out)); else for (const k of Object.keys(v)) leaves(v[k], [...path, k], out); return out; }
function setAt(v, path, x) { if (!path.length) return x; const c = Array.isArray(v) ? [...v] : { ...v }; c[path[0]] = setAt(v[path[0]], path.slice(1), x); return c; }
function getAt(v, path) { for (const p of path) v = v[p]; return v; }
function probes(ptypes, expr, r, count) {
  const lit = literals(expr); const nums = [...lit.n], strs = [...lit.s];
  const nvals = [...L.EDGE_N]; for (const c of nums) { nvals.push(c, c + 1, c - 1, nextUp(c), -nextUp(-c)); } for (const s of strs) nvals.push(s.length - 1, s.length, s.length + 1);
  const svals = [...L.EDGE_S]; for (const s of strs) { svals.push(s, s + 'x', 'x' + s, s.slice(0, -1)); if (s.length) svals.push(s.slice(0, -1) + String.fromCharCode(s.charCodeAt(s.length - 1) + 1), s.slice(0, -1) + String.fromCharCode(s.charCodeAt(s.length - 1) - 1)); } for (const c of nums) if (c >= 0 && c < 40 && Number.isInteger(c)) { svals.push('x'.repeat(c), 'x'.repeat(c + 1), 'x'.repeat(Math.max(0, c - 1))); }
  const out = [];
  while (out.length < count) {
    const base = ptypes.map(t => genVal(t, r, 0.15)); const pi = Math.floor(r() * base.length); const lv = leaves(base[pi]);
    if (!lv.length) { out.push(base); continue; }
    const path = lv[Math.floor(r() * lv.length)]; const cur = getAt(base[pi], path);
    let nv; const x = r();
    if (typeof cur === 'number') nv = nvals[Math.floor(r() * nvals.length)]; else if (typeof cur === 'string') nv = svals[Math.floor(r() * svals.length)]; else if (typeof cur === 'boolean') nv = !cur; else nv = cur;
    const nb = [...base]; nb[pi] = setAt(base[pi], path, nv);
    // also sometimes remove an optional-looking key or set undefined
    out.push(nb);
  }
  return out;
}
function checkRun(orig, cand, inputs) {
  let bad = 0, first = null, n = 0;
  for (const a of inputs) { const o = callOrig(orig, a); let c; try { c = { ok: cand(...a) }; } catch (e) { c = { err: 1 }; } if (o.err) continue; n++;
    if (c.err || !same(o.ok, c.ok)) { bad++; if (!first) first = { in: a, orig: o.ok, cand: c.err ? 'THROW' : c.ok }; } }
  return { bad, first, n };
}
function show(v) { try { return JSON.stringify(v, (k, x) => x === undefined ? '__undef' : typeof x === 'number' && !Number.isFinite(x) || Object.is(x, -0) ? '__' + String(Object.is(x, -0) ? '-0' : x) : x).slice(0, 200); } catch (e) { return String(v); } }
const results = [];
const t0 = Date.now();
for (const F of funcs) {
  if (only && !only.has(F.name)) continue;
  const orig = eval(F.src); const pnames = F.params.map(p => p[0]); const ptypes = F.params.map(p => p[1]);
  const varTypes = Object.fromEntries(F.params); const r = L.rng(1000 + results.length);
  const tf = Date.now();
  // READ: examples (behaviour only)
  let exs = []; let thrown = 0;
  const addEx = (a) => { const o = callOrig(orig, a); if (o.err) { thrown++; return; } exs.push({ env: Object.fromEntries(pnames.map((n, i) => [n, a[i]])), out: o.ok }); };
  for (let i = 0; i < NEX * 3 && exs.length < NEX; i++) addEx(ptypes.map(t => genVal(t, r, 0.2)));
  let status = 'CANT', reason = '', expr = null, cand = null, rounds = 0, detail = null;
  for (rounds = 0; rounds < 5; rounds++) {
    STATS.cands = 0; let e = null; try { e = solve(varTypes, exs, F.ret, { deadline: Date.now() + 25000, depth: 0, cap: 70000, maxSize: 6, lamDepth: 0, perEnum: 5000 }); } catch (x) { reason = 'builder error ' + x.message; }
    if (!e) { reason = reason || 'no program found (size<=7 / time / split failed)'; expr = null; break; }
    let c; try { c = L.compileB(pnames, e); } catch (x) { reason = 'compile ' + x.message; expr = null; break; }
    expr = e; cand = c;
    // ask the old function around the candidate's own literals / edge values
    const pr = probes(ptypes, e, L.rng(77 + rounds), 400); const ck = checkRun(orig, c, pr);
    if (!ck.bad) break;
    let added = 0; for (const a of pr) { const o = callOrig(orig, a); if (o.err) continue; let cv; try { cv = c(...a); } catch (x) { cv = Symbol(); } if (typeof cv === 'symbol' || !same(o.ok, cv)) { addEx(a); if (++added >= 6) break; } }
    if (rounds === 4) { reason = 'still failing after 5 refine rounds'; }
  }
  if (expr && cand) {
    // JUDGE: fresh random + single-leaf edge probes (different seeds than builder's), compared to the original
    const jr = L.rng(900001 + results.length * 7);
    const fresh = Array.from({ length: 3000 }, () => ptypes.map(t => genVal(t, jr, 0.3)));
    const edge = probes(ptypes, [], L.rng(4242 + results.length), 1500).concat(probes(ptypes, expr, L.rng(555 + results.length), 1500));
    const a = checkRun(orig, cand, fresh), b = checkRun(orig, cand, edge);
    // A vs B on the final program
    let ab = 0; for (const inp of fresh.slice(0, 300)) { const env = Object.fromEntries(pnames.map((n, i) => [n, inp[i]])); let x, y; try { x = L.evalA(expr, env); } catch (e) { x = 'E'; } try { y = cand(...inp); } catch (e) { y = 'E'; } if (!same(x, y)) ab++; }
    if (a.bad || b.bad) { status = 'WRONG'; const f = a.first || b.first; detail = { count: a.bad + b.bad, example: { in: show(f.in), orig: show(f.orig), cand: show(f.cand) } }; }
    else status = 'RIGHT';
    detail = { ...(detail || {}), judged: a.n + b.n, AvsB: ab };
  }
  const row = { name: F.name, status, reason, rounds: rounds + 1, examples: exs.length, thrown, ms: Date.now() - tf, cands: STATS.cands, js: expr ? L.toJS(expr) : null, size: expr ? L.size(expr) : null, src: F.src, detail };
  results.push(row); console.log(`${F.name.padEnd(16)} ${status.padEnd(6)} ${row.ms}ms  ${row.js || reason}`.slice(0, 220)); if (status === 'WRONG') console.log('    WRONG ', JSON.stringify(detail.example));
}
fs.writeFileSync(process.env.OUT || 'results.json', JSON.stringify(results, null, 1));
const cnt = {}; for (const x of results) cnt[x.status] = (cnt[x.status] || 0) + 1; console.log(JSON.stringify(cnt), 'total ms', Date.now() - t0);
