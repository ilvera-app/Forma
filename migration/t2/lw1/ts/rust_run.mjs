// Print benchmark functions to Rust (typed subset), compile with rustc, run on aimed+random inputs, compare with the ORIGINAL library function in node.
// usage: node rust_run.mjs [n=300] [libFilter]    -> ../out/rust_results.json, ../out/rust/*.rs
import { readFileSync, writeFileSync, mkdirSync, existsSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { makeRealLoader, ts, AI, callReal } from './harness.mjs';
import { liftSource } from './lift.mjs';
import { makePrinter, RUNTIME, Unprint } from './rust_print.mjs';
import { genValue, mkRng, literalPool } from './inputs.mjs';
const N = Number(process.argv[2] || 300); const filt = process.argv[3];
const table = JSON.parse(readFileSync(path.join(AI, 'rb1/out/table_final.json'), 'utf8'));
const outDir = path.join(AI, 'lw1/out/rust'); mkdirSync(outDir, { recursive: true });

function collect(prog) {
  const defs = {}, consts = {};
  const isFn = (e) => e && e[0] === 'fn';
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
const hex = (x) => { if (Number.isNaN(x)) return 'NaN'; const b = new DataView(new ArrayBuffer(8)); b.setFloat64(0, x); return b.getBigUint64(0).toString(16).padStart(16, '0'); };
const encArg = (ty, v) => ty === 'f64' ? hex(v) : ty === 'bool' ? (v ? 't' : 'f') : 's:' + [...Array(v.length).keys()].map(i => v.charCodeAt(i)).join(',');
const encRes = (ty, v) => { if (ty === 'f64') return typeof v === 'number' ? 'V ' + hex(v) : 'X'; if (ty === 'bool') return typeof v === 'boolean' ? 'V ' + (v ? 't' : 'f') : 'X'; return typeof v === 'string' ? 'V ' + encArg('S', v) : 'X'; };
function driver(root, params, ret) {
  const parse = params.map((t, i) => t === 'f64' ? `let p${i} = hex_f64(toks[${i}]);` : t === 'bool' ? `let p${i} = toks[${i}] == "t";` : `let p${i} = dec_str(toks[${i}]);`).join(' ');
  const call = `${root}(${params.map((_, i) => 'p' + i).join(', ')})`;
  const enc = ret === 'f64' ? 'enc_f64(v)' : ret === 'bool' ? '(if v { "t".to_string() } else { "f".to_string() })' : 'enc_str(&v)';
  return `
use std::io::{self, BufRead};
fn hex_f64(s: &str) -> f64 { if s == "NaN" { f64::NAN } else { f64::from_bits(u64::from_str_radix(s, 16).unwrap()) } }
fn dec_str(s: &str) -> S { let b = &s[2..]; if b.is_empty() { vec![] } else { b.split(',').map(|x| x.parse::<u16>().unwrap()).collect() } }
fn enc_f64(x: f64) -> String { if x.is_nan() { "NaN".to_string() } else { format!("{:016x}", x.to_bits()) } }
fn enc_str(s: &S) -> String { format!("s:{}", s.iter().map(|u| u.to_string()).collect::<Vec<_>>().join(",")) }
fn main() { let stdin = io::stdin(); for line in stdin.lock().lines() { let line = line.unwrap(); let toks: Vec<&str> = line.split(' ').collect(); ${parse} match ${call} { Ok(v) => println!("V {}", ${enc}), Err(e) => println!("E {}", e) } } }
`;
}
const results = []; const real0 = {};
for (const row of table) {
  if (filt && row.lib !== filt) continue;
  const file = path.join(AI, 'rb1/repos', row.lib, 'package', row.file).replace(/\\/g, '/');
  const rec = { lib: row.lib, file: row.file, name: row.name };
  const text = readFileSync(file, 'utf8');
  try {
    const { prog } = liftSource(text, file); const { defs, consts } = collect(prog);
    const root = row.name; const sameNameCount = Object.keys(defs).filter(k => k === root).length;
    if (!defs[root]) { rec.status = 'not-printable'; rec.reason = 'function not found at module top level (' + root + ')'; results.push(rec); continue; }
    const pr = makePrinter(defs, consts);
    const printed = pr.print(root, defs);
    const src = RUNTIME + '\n' + printed.code + '\n' + driver(printed.root, printed.params, printed.ret);
    const base = path.join(outDir, row.lib + '__' + row.name.replace(/[^\w]/g, '_') + (row.file.includes('signed') ? '_' + row.file.replace(/\W/g, '_') : ''));
    writeFileSync(base + '.rs', src);
    const cp = spawnSync('rustc', ['--edition', '2021', '-C', 'opt-level=1', base + '.rs', '-o', base + '.exe'], { encoding: 'utf8' });
    if (cp.status !== 0) { rec.status = 'not-printable'; rec.reason = 'rustc rejected: ' + (cp.stderr.match(/error(\[E\d+\])?: [^\n]*/) || [''])[0].slice(0, 150); rec.rustc = true; results.push(rec); console.log(rec.lib + '/' + rec.name + ': ' + rec.status + ' ' + rec.reason); continue; }
    // inputs typed by the printed parameter types
    const key = file; const real = real0[file] || (real0[file] = makeRealLoader()); const realF = real.get(file, row.name);
    const pool = literalPool(text); const R = mkRng(99); const lines = []; const expect = [];
    const kinds = printed.params.map(t => t === 'f64' ? 'num' : t === 'bool' ? 'bool' : 'str');
    let skipped = 0;
    for (let i = 0; i < N + 200 && lines.length < N; i++) {
      const args = kinds.map(k => genValue(k, R, pool, new Set()));
      let exp; const cr = callReal(realF, args);
      if (cr.hang) { skipped++; continue; }
      if ('e' in cr) exp = 'E ' + (cr.e && cr.e.constructor ? cr.e.constructor.name : 'x'); else exp = encRes(printed.ret, cr.v);
      lines.push(printed.params.map((t, j) => encArg(t, args[j])).join(' ')); expect.push(exp);
    }
    const run = spawnSync(base + '.exe', [], { input: lines.join('\n') + '\n', encoding: 'utf8', timeout: 60000 });
    const got = run.stdout.split('\n').filter(x => x !== '');
    let ok = 0, bad = [], values = 0; const dist = new Set();
    for (let i = 0; i < N; i++) {
      const g = got[i]; const e = expect[i];
      const same = g === e || (g && e && g.startsWith('E ') && e.startsWith('E ') && g.slice(2) === e.slice(2));
      if (same) { ok++; if (e.startsWith('V')) { values++; dist.add(e); } } else if (bad.length < 4) bad.push({ in: lines[i], rust: g, node: e });
    }
    rec.skippedHang = skipped; rec.params = printed.params; rec.ret = printed.ret; rec.n = N; rec.ok = ok; rec.values = values; rec.distinct = dist.size; rec.mismatches = bad;
    rec.status = ok === N && got.length === N ? 'printed-pass' : 'PRINTED-MISMATCH';
    if (rec.status !== 'printed-pass') rec.status = 'PRINTED-MISMATCH';
  } catch (e) {
    if (e instanceof Unprint) { rec.status = 'not-printable'; rec.reason = e.message; } else { rec.status = 'error'; rec.error = String(e.stack || e).slice(0, 300); }
  }
  results.push(rec);
  if (rec.status !== 'not-printable') console.log(rec.lib + '/' + rec.name + ': ' + rec.status + (rec.n ? ` ok=${rec.ok}/${rec.n} values=${rec.values} dist=${rec.distinct}` : '') + (rec.mismatches && rec.mismatches.length ? ' ' + JSON.stringify(rec.mismatches[0]).slice(0, 300) : '') + (rec.error ? rec.error : ''));
}
const c = {}; for (const r of results) c[r.status] = (c[r.status] || 0) + 1; console.log(c);
const why = {}; for (const r of results.filter(r => r.status === 'not-printable')) why[r.reason.replace(/\d+/g, 'N').slice(0, 60)] = (why[r.reason.replace(/\d+/g, 'N').slice(0, 60)] || 0) + 1;
console.log(Object.entries(why).sort((a, b) => b[1] - a[1]).slice(0, 25));
if (!filt) writeFileSync(path.join(AI, 'lw1/out/rust_results.json'), JSON.stringify(results, null, 1));
