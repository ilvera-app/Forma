'use strict';
// READ: TypeScript module (file or folder) -> wish file (exact outside behaviour of every exported function). See FORMAT.md.
// Usage: node read.js MODULE_PATH OUT.wish.json [--n RANDOM_CASES] [--seed S] [--max MAX_CASES]
const fs = require('fs');
const path = require('path');
const { Sandbox, moduleFiles } = require('./sandbox.js');
const { analyzeModule } = require('./analyze.js');
const { Gen } = require('./gen.js');
const { codec, canonText } = require('./codec.js');

function hash(s) { let h = 2166136261; for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
const hasUndef = T => T.t === 'undefined' || (T.t === 'union' && T.of.some(hasUndef));

function readModule(modPath, opt = {}) {
  const N = opt.n || 300, SEED = opt.seed || 20261122, MAX = opt.max || 2500;
  const mod = moduleFiles(modPath);
  const A = analyzeModule(mod);
  const wish = { format: 'readr-wish/1', module: modPath.replace(/\\/g, '/'), functions: [], values: [], cant: [], skipped: [], type_errors: A.diags };
  const sb = new Sandbox(mod);
  const exp = sb.loadExports();
  const loadHits = sb.hits();
  for (const rec of A.results) {
    if (rec.kind === 'type') { wish.skipped.push({ name: rec.name, reason: 'type only (no behaviour)' }); continue; }
    if (rec.kind === 'value') {
      if (sb.loadError || !exp.has(rec.name)) { wish.cant.push({ name: rec.name, reason: sb.loadError || 'value not found at run time' }); continue; }
      if (rec.reach.outside.length) { wish.cant.push({ name: rec.name, reason: 'outside world: not handled yet: ' + rec.reach.outside.join('; ') }); continue; }
      const e = sb.encodeValue(exp.get(rec.name).value); const o = codec.hasOther(e);
      if (o) wish.cant.push({ name: rec.name, reason: 'exported value of a kind not handled yet: ' + o }); else wish.values.push({ name: rec.name, value: e });
      continue;
    }
    if (rec.kind !== 'function') { wish.cant.push({ name: rec.name, reason: rec.cant || ('export kind ' + rec.kind + ' not handled yet') }); continue; }
    if (rec.outside) { wish.cant.push({ name: rec.name, reason: 'outside world: not handled yet: ' + rec.outside.join('; '), found_by: 'static scan' }); continue; }
    if (rec.cant) { wish.cant.push({ name: rec.name, reason: rec.cant }); continue; }
    if (sb.loadError) { wish.cant.push({ name: rec.name, reason: sb.loadError, found_by: 'run' }); continue; }
    const f = exp.get(rec.name) && exp.get(rec.name).value;
    if (typeof f !== 'function') { wish.cant.push({ name: rec.name, reason: 'export is not a function at run time' }); continue; }
    const params = rec.params.map(p => ({ name: p.name, type: p.optional && !hasUndef(p.type) ? { t: 'union', of: [p.type, { t: 'undefined' }] } : p.type, optional: p.optional }));
    const isVoid = rec.returns.t === 'void';
    // ---- inputs
    const G = new Gen(SEED ^ hash(rec.name), rec.nums, rec.strs);
    const ins = [], seenIn = new Set();
    const add = args => { if (ins.length >= MAX) return; const t = JSON.stringify(args.map(a => codec.enc(a))); if (!seenIn.has(t)) { seenIn.add(t); ins.push(t); } };
    // related inputs: a number or text taken from the OTHER arguments (an id that is in the list, an index inside the length, a part of the text)
    const accepts = (T, k) => T.t === k || (T.t === 'union' && T.of.some(x => x.t === k));
    const harvest = (v, out) => {
      if (typeof v === 'number') out.n.push(v);
      else if (typeof v === 'string') { out.s.push(v); out.n.push(v.length, v.length - 1); if (v.length) { const i = G.int(0, v.length - 1), j = G.int(i, v.length); out.s.push(v.slice(i, j)); } }
      else if (Array.isArray(v)) { out.n.push(v.length, v.length - 1, G.int(0, Math.max(0, v.length - 1))); for (const x of v) harvest(x, out); }
      else if (v && typeof v === 'object') for (const k of Object.keys(v)) harvest(v[k], out);
    };
    const rnd = () => {
      const a = params.map(p => G.value(p.type));
      for (let i = 0; i < a.length; i++) {
        if (G.r() >= 0.35) continue;
        const pool = { n: [], s: [] }; a.forEach((v, j) => { if (j !== i) harvest(v, pool); });
        if (accepts(params[i].type, 'number') && pool.n.length) a[i] = G.pick(pool.n);
        else if (accepts(params[i].type, 'string') && pool.s.length) a[i] = G.pick(pool.s);
      }
      return a;
    };
    if (!params.length) add([]);
    params.forEach((p, i) => { for (const s of G.specials(p.type).slice(0, 160)) { const a = rnd(); a[i] = s; add(a); } });
    for (let i = 0; i < params.length; i++) for (let j = i + 1; j < params.length; j++) {
      const si = G.specials(params[i].type).slice(0, 14), sj = G.specials(params[j].type).slice(0, 14);
      for (const x of si) for (const y of sj) { const a = rnd(); a[i] = x; a[j] = y; add(a); }
    }
    // each raw constant of the function (and its lower-case form) in each text/number parameter, with random other arguments
    params.forEach((p, i) => {
      const raw = accepts(p.type, 'string') ? [...new Set((rec.strs || []).flatMap(s => [s, s.toLowerCase()]))].slice(0, 10)
        : accepts(p.type, 'number') ? (rec.nums || []).slice(0, 10) : [];
      if (params.length > 1) for (const c of raw) for (let k = 0; k < 25; k++) { const a = rnd(); a[i] = c; add(a); }
    });
    for (let k = 0; k < N && params.length; k++) add(rnd());
    // ---- run
    const cases = []; let hang = 0, big = 0; let why = null;
    sb.clearHits();
    const outsAll = sb.callMany(f, ins, isVoid);
    for (let q = 0; q < ins.length; q++) {
      const t = ins[q], out = outsAll[q];
      if (out.hang) { hang++; continue; }
      if (out.big) { big++; continue; }
      if (out.harness_error) { why = 'harness error: ' + out.harness_error; break; }
      if (out.throw && out.throw.outside) { why = 'outside world: not handled yet: ' + out.throw.outside; break; }
      if (out.throw && out.throw.engine === 'EvalError') { why = 'code made from text (eval / Function) not handled yet'; break; }
      if (out.throw && out.throw.engine === 'ReferenceError') { why = 'unknown name at run time (ReferenceError)'; break; }
      const o = codec.hasOther(out.ret) || (out.mut && out.mut.map(m => codec.hasOther(m[1])).find(Boolean)) || (out.throw && out.throw.value && codec.hasOther(out.throw.value));
      if (o) { why = 'result of a kind not handled yet: ' + o; break; }
      cases.push({ in: JSON.parse(t), out });
    }
    const hits = sb.hits();
    if (!why && hits.length) why = 'outside world: not handled yet: ' + [...new Set(hits)].join(', ');
    if (!why && !cases.length) why = 'no case finished in time';
    if (why) { wish.cant.push({ name: rec.name, reason: why, found_by: 'run' }); continue; }
    const entry = { name: rec.name, file: rec.file, params, returns: rec.returns, cases, dropped_hang: hang, dropped_big: big };
    if (rec.notes && rec.notes.length) entry.notes = rec.notes;
    wish.functions.push(entry);
  }
  // ---- hidden state check: fresh realm, every case again in reverse order, then forward again; any different answer -> refuse
  if (wish.functions.length) {
    const sb2 = new Sandbox(mod); const exp2 = sb2.loadExports();
    const sb3 = new Sandbox(mod); const exp3 = sb3.loadExports();
    for (const fn of [...wish.functions].reverse()) {
      const isVoid = fn.returns.t === 'void'; let diff = 0;
      const check = (sbx, expx, order) => {
        const got = sbx.callMany(expx.get(fn.name).value, order.map(c => JSON.stringify(c.in)), isVoid);
        order.forEach((c, q) => { if (canonText(got[q]) !== canonText(c.out)) diff++; });
      };
      check(sb2, exp2, [...fn.cases].reverse().concat(fn.cases));
      // third fresh realm: a seeded shuffle, each function alone (the first calls in a realm are where caches start)
      const sh = [...fn.cases]; let s = hash(fn.name) || 1;
      for (let i = sh.length - 1; i > 0; i--) { s = (Math.imul(s, 1103515245) + 12345) >>> 0; const j = s % (i + 1); [sh[i], sh[j]] = [sh[j], sh[i]]; }
      check(sb3, exp3, sh);
      // functions that change a module object (e.g. a cache): also each of the first 300 cases ALONE in a brand-new realm
      if (fn.notes) for (const c of fn.cases.slice(0, 300)) { const sbx = new Sandbox(mod); check(sbx, sbx.loadExports(), [c]); }
      if (diff) { wish.cant.push({ name: fn.name, reason: 'hidden state: ' + diff + ' answers changed when the same inputs were run again in another order', found_by: 'run' }); fn.drop = true; }
    }
    wish.functions = wish.functions.filter(f => !f.drop);
  }
  return wish;
}

if (require.main === module) {
  const args = process.argv.slice(2);
  const opt = {}; const pos = [];
  for (let i = 0; i < args.length; i++) { if (args[i].startsWith('--')) opt[args[i].slice(2)] = +args[++i]; else pos.push(args[i]); }
  const [mp, out] = pos;
  const w = readModule(mp, opt);
  fs.writeFileSync(out, JSON.stringify(w));
  const nc = w.functions.reduce((s, f) => s + f.cases.length, 0);
  console.log(`${mp}: functions ${w.functions.length} (cases ${nc}), values ${w.values.length}, cant ${w.cant.length}${w.cant.length ? ' [' + w.cant.map(c => c.name + ': ' + c.reason).join(' | ') + ']' : ''}`);
}
module.exports = { readModule };
