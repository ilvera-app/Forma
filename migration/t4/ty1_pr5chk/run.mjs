// ty1 RUN: for each of the 181 functions: infer types (source + observed), print typed Rust, compile (-D warnings, clippy), run vs node on typed inputs.
// usage: node run.mjs [N=300] [filter-substring] [--noclippy]
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { table, nodeOf, keyOf, fileOf, TY, AI } from './common.mjs';
import { makeRealLoader, callReal, resetRandom } from '../lw1/ts/harness.mjs';
import { liftSource } from '../lw1/ts/lift.mjs';
import { genValue, mkRng, literalPool, clone, paramHints } from '../lw1/ts/inputs.mjs';
import { AIM } from '../lw1/ts/aim.mjs';
import { makePrinter, Unprint, find, fromTerm, tstr } from './tprint.mjs';
import { RUNTIME, RUNTIME_LIB } from './runtime.mjs';
import { conforms, show, tyOf } from './types.mjs';
import { buildFile } from './build.mjs';
import { DOMAIN } from './domain.mjs';
const NEWCHECKS = process.env.NEWCHECKS === '1';   // coordinator checks: traps, derived strings, harvested library tests, anti-cheat
const TRAPS_STR = ['ß', 'İ', 'ı', 'K', 'ς', 'Σ', '\ud800', '\udc00', 'a\ud83d', '😀', 'é', 'é', '\u0000', '￿', 'İstanbul', 'TITLE', '   ', 'KK', 'ΣΣ', '﻿'];
const TRAPS_NUM = [-0, NaN, Infinity, -Infinity, 2 ** 31 - 1, 2 ** 31, 2 ** 32 - 1, 2 ** 32, -(2 ** 31) - 1, 2 ** 53, 2 ** 53 + 2, 1e21, 5e-324, 1.7976931348623157e308, 0.1 + 0.2, -1.5, 2.5, -2.5, 4294967295.5, 1e300];
const N = Number(process.argv[2] || 300);
const ONLY = process.env.ONLY_PASSED === '1' ? new Set(JSON.parse(readFileSync(TY + '/out/results.json', 'utf8')).filter(r => r.status === 'typed-pass').map(r => r.key)) : null;   // (new checks are applied to the functions that passed the base checks (the rest cannot be refuted: they do not pass) 
const filt = process.argv[3] && !process.argv[3].startsWith('--') ? process.argv[3] : null; const NOCLIPPY = process.argv.includes('--noclippy');
const obs = JSON.parse(readFileSync(TY + '/out/obs.json', 'utf8'));
const outDir = TY + '/out/rust'; mkdirSync(outDir, { recursive: true });
const EXT = [];
const BASE = process.env.TY_BASELINE ? JSON.parse(readFileSync(AI + '/lw1/out/rust_results.json', 'utf8')) : null;

function collect(prog) {
  const defs = {}, consts = {}; const isFn = (e) => e && e[0] === 'fn';
  for (const s of prog) {
    if (s[0] === 'fndecl') defs[s[1]] = s[2];
    else if ((s[0] === 'var' || s[0] === 'let' || s[0] === 'const') && s[1][0] === 'pobj' && s[2] && s[2][0] === 'var' && s[2][1] === 'Math') { for (const [k, p] of s[1][1]) if (p[0] === 'pvar' && k[0] === 'str') consts[p[1]] = ['get', ['var', 'Math'], k]; }
    else if ((s[0] === 'var' || s[0] === 'let' || s[0] === 'const') && s[1][0] === 'pvar' && s[2]) { if (isFn(s[2])) defs[s[1][1]] = s[2][1]; else consts[s[1][1]] = s[2]; }
    else if (s[0] === 'expr' && s[1][0] === 'assign' && s[1][1] === '=' && isFn(s[1][3])) {
      const t = s[1][2]; if (t[0] === 'get' && t[1][0] === 'var' && t[2][0] === 'str') { if (t[1][1] === 'module' && t[2][1] === 'exports') defs['module.exports'] = s[1][3][1]; else if (t[1][1] === 'exports') defs[t[2][1]] = s[1][3][1]; }
    }
  }
  return { defs, consts };
}
// ---- type -> input generator / encoder (JS side)
const hex = (x) => { if (Number.isNaN(x)) return 'NaN'; const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const units = (s) => '[' + [...Array(s.length).keys()].map(i => s.charCodeAt(i)).join(',') + ']';
let INPUT_MODE = true;
function enc(v, t) {          // value -> JSON text, or null when the value does not have type t
  t = find(t);
  if (t === 'num') return typeof v === 'number' ? '"' + hex(v) + '"' : null;
  if (t === 'bool') return typeof v === 'boolean' ? String(v) : null;
  if (t === 'str') return typeof v === 'string' ? units(v) : null;
  if (t === 'date') return v instanceof Date ? '"' + hex(v.getTime()) + '"' : null;
  if (t === 'void') return v === undefined ? 'null' : null;
  if (t.k === 'opt') { if (v === undefined) return 'null'; if (v === null) return null; return enc(v, t.e); }   // T3: Option = value | undefined; JS null is OUTSIDE the domain (cannot be told apart from undefined)
  if (t.k === 'tup') { if (!Array.isArray(v) || v.length !== t.es.length) return null; const xs = v.map((x, i) => enc(x, t.es[i])); return xs.includes(null) ? null : '[' + xs.join(',') + ']'; }
  if (t.k === 'uni') { if (typeof v === 'number' && t.alts.includes('num')) return '{"n":"' + hex(v) + '"}'; if (typeof v === 'string' && t.alts.includes('str')) return '{"s":' + units(v) + '}'; if (typeof v === 'boolean' && t.alts.includes('bool')) return '{"b":' + v + '}'; return null; }
  if (t.k === 'nul') { if (v === null) return 'null'; if (v === undefined) return null; return enc(v, t.e); }   // T4: Nul<T> = T or JS null (undefined is outside)
  if (t.k === 'vec') { if (!Array.isArray(v)) return null; const xs = v.map(x => enc(x, t.e)); return xs.includes(null) ? null : '[' + xs.join(',') + ']'; }
  if (t.k === 'rec') { if (v === null || typeof v !== 'object' || Array.isArray(v)) return null; const parts = []; for (const [k, ft] of t.f) { if (k in v) { if (INPUT_MODE && v[k] === undefined && find(ft).pres) return null; const x = enc(v[k], ft); if (x === null) return null; parts.push(JSON.stringify(k) + ':' + x); } else if (find(ft).k !== 'opt') return null; } for (const k of Object.keys(v)) if (!t.f.has(k)) { /* extra fields are ignored by the typed version only if never read */ } return '{' + parts.join(',') + '}'; }
  return null;
}
function gen(t, R, pool, nil, depth = 0) {
  t = find(t);
  if (NEWCHECKS && t === 'str' && R.r() < 0.25) return R.pick(TRAPS_STR);
  if (NEWCHECKS && t === 'num' && R.r() < 0.25) return R.pick(TRAPS_NUM);
  if (t === 'num') return genValue('num', R, pool, new Set()); if (t === 'bool') return R.r() < 0.5; if (t === 'str') return genValue('str', R, pool, new Set());
  if (t === 'date') return new Date(R.r() < 0.1 ? NaN : R.r() < 0.5 ? Math.floor((R.r() - 0.3) * 4e12) : genValue('num', R, pool, new Set()));
  if (t.k === 'opt') return R.r() < 0.25 ? nil : gen(t.e, R, pool, nil, depth + 1);
  if (t.k === 'tup') return t.es.map(x => gen(x, R, pool, nil, depth + 1));
  if (t.k === 'uni') { const a = R.pick(t.alts); return gen(a, R, pool, nil, depth + 1); }
  if (t.k === 'nul') return R.r() < 0.25 ? null : gen(t.e, R, pool, nil, depth + 1);
  if (t.k === 'vec') { const n = depth > 1 ? 0 : R.r() < 0.15 ? 0 : 1 + R.int(5); return Array.from({ length: n }, () => gen(t.e, R, pool, nil, depth + 1)); }
  if (t.k === 'rec') { const o = {}; for (const [k, ft] of t.f) { const v = gen(ft, R, pool, nil, depth + 1); if (v !== undefined) o[k] = v; } return o; }
  return undefined;
}
// ---- Rust driver generation
function rustDriver(printed, structsInfo) {
  const decs = new Map(), encs = new Map(); const decCode = [], encCode = [];
  const nm = (t) => t.replace(/[^\w]+/g, '_').replace(/^_+|_+$/g, '');
  function dec(t) {     // returns the name of a fn(&J)->RustType
    t = find(t); const rt = printed.rustOf(t); const name = 'dec_' + nm(rt).toLowerCase(); if (decs.has(name)) return name; decs.set(name, 1);
    let body;
    if (t === 'num') body = `match j { J::S(s) => if s == "NaN" { f64::NAN } else { f64::from_bits(u64::from_str_radix(s, 16).unwrap()) }, _ => panic!("num") }`;
    else if (t === 'date') body = `match j { J::S(s) => JsDate(if s == "NaN" { f64::NAN } else { f64::from_bits(u64::from_str_radix(s, 16).unwrap()) }), _ => panic!("date") }`;
    else if (t === 'bool') body = `match j { J::B(b) => *b, _ => panic!("bool") }`;
    else if (t === 'str') body = `match j { J::A(a) => a.iter().map(|x| match x { J::N(n) => *n as u16, _ => panic!() }).collect(), _ => panic!("str") }`;
    else if (t.k === 'tup') { const ds = t.es.map(dec); body = `match j { J::A(a) => (${ds.map((d, i) => `${d}(&a[${i}])`).join(', ')}${t.es.length === 1 ? ',' : ''}), _ => panic!("tup") }`; }
    else if (t.k === 'uni') { const U = rt; body = `match j { J::O(o) => match o[0].0.as_str() { ${t.alts.map(a => `"${a[0]}" => ${U}::${a[0].toUpperCase() + a.slice(1)}(${dec(a)}(&o[0].1))`).join(', ')}, _ => panic!("uni") }, _ => panic!("uni") }`; }
    else if (t.k === 'opt' || t.k === 'nul') { const d = dec(t.e); body = `match j { J::Null => None, _ => Some(${d}(j)) }`; }
    else if (t.k === 'vec') { const d = dec(t.e); body = `match j { J::A(a) => a.iter().map(${d}).collect(), _ => panic!("vec") }`; }
    else if (t.k === 'rec') { const fs = [...t.f].map(([k, ft]) => { const d = dec(ft); const optional = find(ft).k === 'opt'; return `${rf(k)}: match o.iter().find(|(n, _)| n == ${JSON.stringify(k)}) { Some((_, x)) => ${d}(x), None => ${optional ? 'None' : 'panic!("missing field")'} }`; }); body = `match j { J::O(o) => ${rt} { ${fs.join(', ')} }, _ => panic!("rec") }`; }
    decCode.push(`#[allow(dead_code)] fn ${name}(j: &J) -> ${rt} { ${body} }`); return name;
  }
  function en(t) {
    t = find(t); const rt = printed.rustOf(t); const name = 'enc_' + nm(rt).toLowerCase(); if (encs.has(name)) return name; encs.set(name, 1);
    let body;
    if (t === 'num') body = `if x.is_nan() { "\\"NaN\\"".to_string() } else { format!("\\"{:016x}\\"", x.to_bits()) }`;
    else if (t === 'date') body = `if x.0.is_nan() { "\\"NaN\\"".to_string() } else { format!("\\"{:016x}\\"", x.0.to_bits()) }`;
    else if (t === 'bool') body = `x.to_string()`;
    else if (t === 'str') body = `format!("[{}]", x.iter().map(|u| u.to_string()).collect::<Vec<_>>().join(","))`;
    else if (t === 'void') body = `"null".to_string()`;
    else if (t.k === 'tup') { const es = t.es.map(en); body = `format!("[{}]", [${es.map((e, i) => `${e}(&x.${i})`).join(', ')}].join(","))`; }
    else if (t.k === 'uni') { const U = rt; body = `match x { ${t.alts.map(a => `${U}::${a[0].toUpperCase() + a.slice(1)}(v) => format!("{{\\"${a[0]}\\":{}}}", ${en(a)}(${a === 'bool' ? 'v' : '&v'}))`).join(', ')} }`; }
    else if (t.k === 'opt' || t.k === 'nul') { const e = en(t.e); body = `match x { None => "null".to_string(), Some(v) => ${e}(v) }`; }
    else if (t.k === 'vec') { const e = en(t.e); body = `format!("[{}]", x.iter().map(${e}).collect::<Vec<_>>().join(","))`; }
    else if (t.k === 'rec') { const parts = [...t.f].map(([k, ft]) => { const e = en(ft); const isOpt = find(ft).k === 'opt'; const always = (printed.structAlways.get(rt) || new Set()).has(k); return isOpt && always ? `parts.push(format!("{}:{}", ${JSON.stringify(JSON.stringify(k))}, match &x.${rf(k)} { Some(v) => ${en(find(ft).e)}(v), None => "null".to_string() }));` : isOpt ? `if let Some(v) = &x.${rf(k)} { parts.push(format!("{}:{}", ${JSON.stringify(JSON.stringify(k))}, ${en(find(ft).e)}(v))); }` : `parts.push(format!("{}:{}", ${JSON.stringify(JSON.stringify(k))}, ${e}(&x.${rf(k)})));`; }); body = `let mut parts: Vec<String> = vec![]; ${parts.join(' ')} format!("{{{}}}", parts.join(","))`; }
    const pt = t === 'void' ? '&()' : t.k === 'vec' ? '&[' + printed.rustOf(t.e) + ']' : '&' + rt; encCode.push(`#[allow(dead_code)] fn ${name}(x: ${pt}) -> String { ${body} }`); return name;
  }
  const rf = printed.fieldName;
  const decs2 = printed.params.map(p => dec(p.ty)); const retEnc = printed.ret === 'void' ? null : en(printed.ret);
  const retEnc2 = en(printed.ret);
  const call = `${printed.root}(${printed.params.map((p, i) => { const T = p.ty; const byRef = T === 'str' || (T.k === 'vec' || T.k === 'rec'); return (byRef ? '&' : '') + 'a' + i; }).join(', ')})`;
  const decl = printed.params.map((p, i) => `let a${i} = ${decs2[i]}(&_args[${i}]);`).join(' ');
  const okOut = printed.throws ? `match ${call} { Ok(v) => println!("V {}", ${retEnc2}(&v)), Err(e) => println!("E {} {}", e.class, enc_s(&e.msg)) }` : `let v = ${call}; println!("V {}", ${retEnc2}(&v));`;
  const needS = `fn enc_s(x: &S) -> String { format!("[{}]", x.iter().map(|u| u.to_string()).collect::<Vec<_>>().join(",")) }`;
  const parser = `
#[allow(dead_code)] #[derive(Debug, Clone)] enum J { Null, B(bool), N(f64), S(String), A(Vec<J>), O(Vec<(String, J)>) }
struct P<'a> { b: &'a [u8], i: usize }
impl<'a> P<'a> {
  fn ws(&mut self) { while self.i < self.b.len() && (self.b[self.i] == b' ') { self.i += 1; } }
  fn val(&mut self) -> J { self.ws(); match self.b[self.i] {
    b'n' => { self.i += 4; J::Null } b't' => { self.i += 4; J::B(true) } b'f' => { self.i += 5; J::B(false) }
    b'"' => { self.i += 1; let st = self.i; while self.b[self.i] != b'"' { self.i += 1; } let s = std::str::from_utf8(&self.b[st..self.i]).unwrap().to_string(); self.i += 1; J::S(s) }
    b'[' => { self.i += 1; let mut v = vec![]; loop { self.ws(); if self.b[self.i] == b']' { self.i += 1; break; } v.push(self.val()); self.ws(); if self.b[self.i] == b',' { self.i += 1; } } J::A(v) }
    b'{' => { self.i += 1; let mut v = vec![]; loop { self.ws(); if self.b[self.i] == b'}' { self.i += 1; break; } let k = match self.val() { J::S(s) => s, _ => panic!() }; self.ws(); self.i += 1; let x = self.val(); v.push((k, x)); self.ws(); if self.b[self.i] == b',' { self.i += 1; } } J::O(v) }
    _ => { let st = self.i; while self.i < self.b.len() && (self.b[self.i] == b'-' || self.b[self.i].is_ascii_digit()) { self.i += 1; } J::N(std::str::from_utf8(&self.b[st..self.i]).unwrap().parse().unwrap()) } } }
}`;
  en('str'); return `${parser}\n${decCode.join('\n')}\n${encCode.join('\n')}\nfn main() { use std::io::BufRead; let stdin = std::io::stdin(); for line in stdin.lock().lines() { let line = line.unwrap(); let mut p = P { b: line.as_bytes(), i: 0 }; let _args = match p.val() { J::A(a) => a, _ => panic!() }; ${decl} ${okOut} } }\n`;
}
import { readdirSync, statSync } from 'node:fs';
function harvest(lib) {   // the library's own test files (if the package ships any) -> literals as extra real inputs
  const root = AI + '/rb1/repos/' + lib + '/package'; const files = [];
  const walkAll = (d, depth) => { let es; try { es = readdirSync(d); } catch { return; } for (const e of es) { const p = d + '/' + e; let st; try { st = statSync(p); } catch { continue; } if (st.isDirectory()) { if (depth < 3 && e !== 'node_modules') walkAll(p, depth + 1); } else if (/\.m?js$/.test(e)) files.push(p); } };
  let es = []; try { es = readdirSync(root); } catch { }
  for (const e of es) { if (e === 'node_modules') continue; const p = root + '/' + e; let st; try { st = statSync(p); } catch { continue; } if (st.isDirectory()) { if (/^(tests?|__tests__|spec)$/i.test(e)) walkAll(p, 0); } else if (/^tests?\.m?js$/i.test(e)) files.push(p); }
  const strs = new Set(), nums = new Set();
  for (const f of files.slice(0, 40)) { try { const p = literalPool(readFileSync(f, 'utf8')); p.strs.forEach(x => strs.add(x)); p.nums.forEach(x => nums.add(x)); } catch { } }
  return { files: files.length, pool: { strs: [...strs], nums: [...nums] } };
}
// ---- main loop
const results = []; const real0 = {};
let cnt = 0;
for (const row of table) {
  const key = keyOf(row); if (filt && !key.includes(filt)) continue;
  if (ONLY && !ONLY.has(key)) continue;
  const rec = { key, lib: row.lib, name: row.name };
  const { file, text, node, sf } = nodeOf(row);
  try {
    const { prog } = liftSource(text, file); const { defs, consts } = collect(prog);
    // PR3 B5: `import { a as b } from './x.js'` (relative): b gets x.js's top-level definition of a. Literal constants always; functions only when
    // no other top-level name of x.js clashes with a different local definition (then x.js's helpers come along so the function's own names resolve).
    for (const s0 of prog) if (s0[0] === 'import' && typeof s0[1] === 'string' && s0[1].startsWith('.')) {
      try {
        const f2 = path.resolve(path.dirname(file), s0[1]).split(path.sep).join('/'); const t2 = readFileSync(f2, 'utf8'); const c2 = collect(liftSource(t2, f2).prog);
        const same = (x, y) => JSON.stringify(x) === JSON.stringify(y);
        const clash = [...Object.keys(c2.defs), ...Object.keys(c2.consts)].some(n => (defs[n] && !same(defs[n], c2.defs[n])) || (consts[n] && !same(consts[n], c2.consts[n])));
        for (const [loc, ex] of s0[2]) {
          if (defs[loc] || consts[loc]) continue;
          const ce = c2.consts[ex];
          if (ce && ['regex', 'num', 'str', 'bool'].includes(ce[0]) && (loc === ex || true)) consts[loc] = ce;
          else if (c2.defs[ex] && loc === ex && !clash) { for (const [n, d] of Object.entries(c2.defs)) if (!defs[n]) defs[n] = d; for (const [n, c] of Object.entries(c2.consts)) if (!consts[n]) consts[n] = c; }
        }
      } catch (e) { /* unreadable import: names stay unknown (Unprint later) */ }
    }
    const root = row.name; if (!defs[root]) { rec.status = 'not-printable'; rec.reason = 'function not found at module top level'; results.push(rec); continue; }
    const arity = defs[root].params.length; const o = obs[key] || {};
    // ---- inference: evidence -> seeds (library's own calls). Try with seeds, then without.
    const seedsFor = {};
    for (const [k, id] of Object.entries(obs)) { /* seeds for helpers come from their own library-call evidence */ }
    const seedTerms = (kk) => { const e = obs[kk]; if (!e || !e.lib || !e.lib.n) return null; return e.lib.params; };
    // map helper names to obs keys of the same file
    const seedsAll = {}; const unionNum = {};   // T3: params whose recorded library calls mix number with text (union): the intended domain is the numeric one
    for (const r2 of table) { if (r2.lib === row.lib && r2.file === row.file) { const e = obs[keyOf(r2)]; if (e && e.lib && e.lib.n && defs[r2.name]) { const ar = defs[r2.name].params.length; seedsAll[r2.name] = e.lib.params.slice(0, ar).map(t => { try { return fromTerm(t); } catch { return null; } }); unionNum[r2.name] = e.lib.params.slice(0, ar).map(t => !!(t && t.union && t.union.every(u => typeof u === 'string') && t.union.includes('num'))); } } }
    // T3: helpers of the same file without (complete) library-call seeds get a seed from the source hint when it names exactly one kind
    for (const r2 of table) { if (r2.lib === row.lib && r2.file === row.file && defs[r2.name] && r2.name !== root) { const cur = seedsAll[r2.name]; if (!cur || cur.some(x => !x)) { try { const nn = nodeOf(r2); const hs = paramHints(nn.node, nn.sf); const KT = { str: 'str', num: 'num', bool: 'bool' }; const sd = hs.map(h => { const ks = [...h.hints].filter(k => KT[k]); return ks.length === 1 ? fromTerm(KT[ks[0]]) : null; }); seedsAll[r2.name] = sd.map((x, i) => (cur && cur[i]) || x); } catch { } } } }
    // no library-call evidence for the root: seeds from source hints; ambiguous string/array hints are decided by running the real function (which kind runs without throwing)
    if (!seedsAll[root] || seedsAll[root].some(x => !x)) {
      const hs = paramHints(node, sf); const realT = (real0[file] || (real0[file] = makeRealLoader())).get(file, row.name); const poolT = literalPool(text); const RT = mkRng(31337);
      const kindTerm = { str: 'str', num: 'num', bool: 'bool', arr: { vec: '?' } };
      const sd = hs.map((h, i) => {
        const ks = [...h.hints].filter(k => kindTerm[k]); if (ks.length === 1) return fromTerm(kindTerm[ks[0]]); if (ks.length === 0) return null;
        const score = {}; for (const k of ks) { let okc = 0; for (let t = 0; t < 40; t++) { const args = hs.map((h2, j) => { const kk = j === i ? k : (() => { const k2 = [...h2.hints].filter(x => kindTerm[x]); return k2.length ? RT.pick(k2) : 'str'; })(); return genValue(kk, RT, poolT, h2.keys); }); resetRandom(); const cr = callReal(realT, clone(args)); if (!cr.hang && cr.e === undefined) okc++; } score[k] = okc; }
        const best = ks.slice().sort((a, b) => score[b] - score[a]); rec.kindTrial = rec.kindTrial || {}; rec.kindTrial[i] = score; if (score[best[0]] > score[best[1]]) return fromTerm(kindTerm[best[0]]); rec.tieStr = true; return ks.includes('str') && score.str >= 5 ? fromTerm('str') : null; });
      if (sd.some(x => x)) seedsAll[root] = sd.map((x, i) => (seedsAll[root] && seedsAll[root][i]) || x);
    }
    for (const [dk, dv0] of Object.entries(DOMAIN)) { if (dk.startsWith(row.lib + '/')) { const fnm = dk.slice(row.lib.length + 1); seedsAll[fnm] = dv0.map(t => fromTerm(t)); if (fnm === root) rec.domainHint = true; } }
    let printed, how = 'source+library calls';
    const realMod = (real0[file] || (real0[file] = makeRealLoader())); try { realMod.get(file, root); } catch { }
    const cvals = {}; try { const mm = realMod.load(file); for (const nm of Object.keys(consts)) if (nm in mm.all && typeof mm.all[nm] !== "function") cvals[nm] = mm.all[nm]; } catch { }
    const noInit = new Set(); let lastSeeds = null;
    const attempt = (seeds) => { lastSeeds = seeds; let forceThrows = new Set(); for (let it = 0; it < 5; it++) { const pr = makePrinter(defs, consts, { seeds, values: cvals, forceThrows, noInit }); const out = pr.print(root); if ([...pr.needThrows].every(x => forceThrows.has(x))) return out; pr.needThrows.forEach(x => forceThrows.add(x)); } throw new Unprint('throws analysis did not settle'); };
    if (process.env.V === '3') console.log('SEEDS', key, JSON.stringify(seedsAll[root] && seedsAll[root].map(x => x && tstr(x))));
    try { printed = attempt(seedsAll); }
    catch (e1) {
      if (!(e1 instanceof Unprint)) throw e1; if (process.env.V === '3') console.log('E1', e1.message);
      let done = false;
      if (Object.values(unionNum).some(a => a.some(x => x))) { try { const sp = {}; for (const [k, v] of Object.entries(seedsAll)) sp[k] = v.map((x, i) => (unionNum[k] && unionNum[k][i]) ? 'num' : x); printed = attempt(sp); how = 'source + library calls; union number|text params taken as number (intended domain)'; done = true; } catch (e3) { if (!(e3 instanceof Unprint)) throw e3; if (process.env.V === '3') console.log('E3', e3.message, e3.stack.split(String.fromCharCode(10)).slice(1, 6).join(' | ')); } }
      if (!done) try { printed = attempt({}); how = 'source only (library-call evidence conflicted: ' + e1.message.slice(0, 60) + ')'; } catch (e2) { if (/undetermined/.test(e2.message)) throw e1; throw e2; }
    }
    rec.how = how; rec.types = printed.types; rec.retType = printed.retType;
    // typed inputs
    const printer = { ...printed };
    const types = printed.params.map(p => p.ty);
    const structList = []; const rustOf = (t) => rtyStr(t);
    function rtyStr(t) { t = find(t); if (t.k === 'tup') { const txt = '(' + t.es.map(rtyStr).join(', ') + (t.es.length === 1 ? ',' : '') + ')'; return (printed.tupAlias && printed.tupAlias.get(txt)) || txt; } if (t.k === 'uni') return 'U' + t.alts.map(a => a[0].toUpperCase() + a.slice(1)).join(''); if (t === 'num') return 'f64'; if (t === 'bool') return 'bool'; if (t === 'str') return 'S'; if (t === 'date') return 'JsDate'; if (t === 'void') return '()'; if (t.k === 'vec') return 'Vec<' + rtyStr(t.e) + '>'; if (t.k === 'opt' || t.k === 'nul') return 'Option<' + rtyStr(t.e) + '>'; const key2 = [...t.f].map(([n, x]) => n + ':' + rtyStr(x)).sort().join(','); const m = printed.structNames.get(key2); if (!m) throw new Unprint('internal: struct not registered ' + key2); return m; }
    const base = path.join(outDir, row.lib + '__' + row.name.replace(/[^\w]/g, '_') + (row.file.includes('signed') ? '_' + row.file.replace(/\W/g, '_') : ''));
    let bd;
    for (let rtry = 0; rtry < 4; rtry++) {     // T4: rustc "value assigned to `x` is never read": the dead initial value of x is not printed (a read before a write is then a rustc error, never a silent change)
      printed.rustOf = rustOf; printed.fieldName = (n) => printed.fieldName0(n);
      const src = RUNTIME_LIB + '\n' + printed.code + '\n' + rustDriver(printed);
      writeFileSync(base + '.rs', src);
      bd = buildFile(base, { clippy: !NOCLIPPY }); rec.fmt = bd.fmt;
      const mm = bd.rustc !== 'ok' && /value assigned to `(\w+)` is never read/.exec(bd.rustc); if (!mm) break;
      { // PR5 A9: the dead first value is skipped only in the function that rustc names (the same variable name in another function keeps its value)
        const full = spawnSync('rustc', ['--edition', '2021', '-D', 'warnings', '--emit=metadata', '-o', base + '.rmeta', base + '.rs'], { encoding: 'utf8', maxBuffer: 1 << 26 }); const srcL = readFileSync(base + '.rs', 'utf8').split(/\r?\n/); let added = 0;
        for (const m of (full.stderr || '').matchAll(/value assigned to `(\w+)` is never read\s*\r?\n\s*-->\s*[^\r\n]*?:(\d+):\d+/g)) { let ln = Number(m[2]) - 1; while (ln >= 0 && !/^\s*(pub )?fn (\w+)/.test(srcL[ln])) ln--; const fm = ln >= 0 && /^\s*(pub )?fn (\w+)/.exec(srcL[ln]); if (fm && !noInit.has(fm[2] + ':' + m[1])) { noInit.add(fm[2] + ':' + m[1]); added++; } }
        if (!added) noInit.add(mm[1]); }
      printed = attempt(lastSeeds);
    }
    if (bd.rustc !== 'ok') { rec.status = 'not-printable'; rec.reason = 'rustc rejected: ' + bd.rustc; rec.rustc = true; results.push(rec); console.log(key + ': ' + rec.reason); continue; }
    if (!NOCLIPPY) rec.clippy = bd.clippy;
    // ---- inputs: generated of the inferred types + replay of the library's own recorded calls + aimed
    const real = real0[file] || (real0[file] = makeRealLoader()); const realF = real.get(file, row.name);
    const pool = literalPool(text); const R = mkRng(4242);
    if (NEWCHECKS) { const h = harvest(row.lib); rec.harvest = h.files; for (const x of h.pool.strs) if (!pool.strs.includes(x)) pool.strs.push(x); for (const x of h.pool.nums) if (!pool.nums.includes(x)) pool.nums.push(x); } const nilOf = undefined;
    const cases = []; const sources = [];
    const revive = (j) => JSON.parse(j, (k, x) => x === '__undef' ? undefined : x === '__NaN' ? NaN : x === '__Infinity' ? Infinity : x === '__-Infinity' ? -Infinity : x);
    let libTot = 0, libIn = 0;
    // (revive can't return undefined inside JSON.parse reviver for array items correctly: patch holes)
    const reviveArgs = (j) => { const a = JSON.parse(j); const fix = (x) => x === '__undef' ? undefined : x === '__NaN' ? NaN : x === '__Infinity' ? Infinity : x === '__-Infinity' ? -Infinity : Array.isArray(x) ? x.map(fix) : x && typeof x === 'object' ? Object.fromEntries(Object.entries(x).map(([k, v]) => [k, fix(v)])) : x; return fix(a); };
    for (const sj of (o.lib && o.lib.samples) || []) { try { const a = reviveArgs(sj).slice(0, arity); while (a.length < arity) a.push(undefined); libTot++; if (types.every((t, i) => enc(a[i], t) !== null)) { libIn++; cases.push(a); sources.push('lib'); } } catch { } }
    const aim = AIM[row.lib + '/' + row.name];
    for (let i = 0; cases.length < N + libIn && i < N * 3; i++) {
      let a; if (aim && R.r() < 0.5) { a = aim(R); if (!types.every((t, j) => enc(a[j], t) !== null)) a = null; }
      if (!a) a = types.map(t => gen(t, R, pool, nilOf));
      cases.push(a); sources.push(aim ? 'aim/gen' : 'gen');
    }
    if (NEWCHECKS) { const sIdx = types.map((t, i) => find(t) === 'str' ? i : -1).filter(i => i >= 0); if (sIdx.length >= 2) for (let ci = libIn; ci < cases.length; ci++) if (R.r() < 0.5) { const a = cases[ci]; const si = R.pick(sIdx); const sj = R.pick(sIdx.filter(x => x !== si)); const src0 = a[si]; if (typeof src0 === 'string' && src0.length) { const m = R.int(3), x = R.int(src0.length + 1), y = x + R.int(src0.length - x + 1); a[sj] = m === 0 ? src0.slice(0, x) : m === 1 ? src0.slice(x) : src0.slice(x, y); } } }
    const lines = [], expect = []; let skipped = 0; const outNums = new Set(), outStrs = new Set();
    for (let ci = 0; ci < cases.length; ci++) {
      const args = cases[ci]; const encd = types.map((t, j) => enc(args[j], t)); if (encd.includes(null)) { skipped++; continue; }
      const a1 = clone(args); resetRandom(); const cr = callReal(realF, a1); if (cr.hang || cr.heavy) { skipped++; continue; }
      let ex; if ('e' in cr) ex = 'E ' + (cr.e && cr.e.constructor ? cr.e.constructor.name : 'x') + ' ' + (cr.e && typeof cr.e.message === 'string' ? units(cr.e.message) : '[]');
      else { INPUT_MODE = false; const ev = enc(cr.v, printed.ret); INPUT_MODE = true; if (ev === null) { ex = 'X ' + typeof cr.v; } else ex = 'V ' + ev; const fl = (v, d) => { if (d > 4) return; if (typeof v === 'number') outNums.add(v); else if (typeof v === 'string') outStrs.add(v); else if (v && typeof v === 'object') for (const x of Object.values(v)) fl(x, d + 1); }; fl(cr.v, 0); }
      lines.push('[' + encd.join(',') + ']'); expect.push(ex);
    }
    const rr = spawnSync(base + '.exe', [], { input: lines.join('\n') + '\n', encoding: 'utf8', timeout: 60000, maxBuffer: 1 << 28 });
    const got = (rr.stdout || '').split('\n').filter(x => x !== '');
    let ok = 0, thrown = 0, values = 0; const bad = []; const dist = new Set();
    for (let i = 0; i < lines.length; i++) {
      const g = got[i], e = expect[i];
      if (g === e) { ok++; if (e[0] === 'V') { values++; dist.add(e); } else thrown++; }
      else if (bad.length < 4) bad.push({ in: lines[i].slice(0, 200), rust: (g || '').slice(0, 120), node: e.slice(0, 120) });
    }
    if (NEWCHECKS) {   // ANTI-CHEAT: literals in the printed function copied from the recorded test outputs (and not in the JS source)
      const srcPool = literalPool(text); const srcNums = new Set(srcPool.nums), srcStrs = new Set(srcPool.strs); let cheat = 0; const seenLit = new Set();
      for (const m of printed.code.matchAll(/(?<![\w.])-?\d+(?:\.\d+)?(?:e[+-]?\d+)?(?:_f64)?/g)) { const v = Number(m[0].replace('_f64', '')); if (!seenLit.has(m[0]) && outNums.has(v) && !srcNums.has(v) && !srcNums.has(Math.abs(v)) && Math.abs(v) > 2) { seenLit.add(m[0]); cheat++; } }
      for (const m of printed.code.matchAll(/s_lit\("((?:[^"\\]|\\.)*)"\)/g)) { let v; try { v = JSON.parse('"' + m[1] + '"'); } catch { continue; } if (!seenLit.has('s' + m[1]) && v.length > 1 && outStrs.has(v) && !srcStrs.has(v)) { seenLit.add('s' + m[1]); cheat++; } }
      rec.cheatLiterals = cheat;
    }
    Object.assign(rec, { n: lines.length, ok, values, distinct: dist.size, thrown, skipped, libCalls: libTot, libCovered: libIn, mismatches: bad, nSrc: o.lib ? o.lib.n : 0 });
    rec.status = NEWCHECKS && rec.cheatLiterals >= 3 ? 'REFUTED-ANTICHEAT' : ok === lines.length && got.length === lines.length && lines.length >= 20 ? 'typed-pass' : (lines.length < 20 ? 'TOO-FEW-SAMPLES' : 'TYPED-MISMATCH');
    rec.params = printed.types; rec.ret = printed.retType; rec.throws = printed.throws; rec.sig = printed.sig;
  } catch (e) {
    if (e instanceof Unprint) { rec.status = 'not-printable'; rec.reason = e.message; if (process.env.V === '2') console.log(String(e.stack).split(String.fromCharCode(10)).slice(1, 7).join(String.fromCharCode(10))); } else { rec.status = 'error'; rec.error = String(e.stack || e).slice(0, 400); }
  }
  results.push(rec);
  if (process.env.V && rec.status === 'not-printable') console.log(key + ': NP ' + rec.reason);
  if (rec.status !== 'not-printable') console.log(key + ': ' + rec.status + (rec.n ? ` ok=${rec.ok}/${rec.n} values=${rec.values} dist=${rec.distinct} lib=${rec.libCovered}/${rec.libCalls} clippy=${rec.clippy}` : '') + (rec.mismatches && rec.mismatches.length ? ' ' + JSON.stringify(rec.mismatches[0]).slice(0, 300) : '') + (rec.error ? rec.error : ''));
}
const c = {}; for (const r of results) c[r.status] = (c[r.status] || 0) + 1; console.log(c);
const why = {}; for (const r of results.filter(r => r.status === 'not-printable')) { const k2 = (r.reason || '').replace(/\d+/g, 'N').slice(0, 60); why[k2] = (why[k2] || 0) + 1; }
console.log(Object.entries(why).sort((a, b) => b[1] - a[1]).slice(0, 30));
writeFileSync(TY + (filt ? '/out/results_partial.json' : NEWCHECKS ? '/out/results_newchecks.json' : '/out/results.json'), JSON.stringify(results, null, 1));
