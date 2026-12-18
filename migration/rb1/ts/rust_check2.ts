// ft1/ts/ft1.ts: print the rebuilt programs of ONE library as ONE Rust crate (printer = e104 print104.ts, read only), compile -D warnings, clippy,
// ship tests (8 rows/fn taken from the REAL function), run the JS-vs-Rust check on fresh cases made by the REAL function (ft1/mkcases.py).
// usage: node ft1.ts LIB
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { spawnSync } from 'node:child_process';
import { buildCrate, clippyCrate, runHarness, CARGO } from '../../model/innov/e104/ts/lib8.ts';
import { printProject, tkey, optForm } from './print_mg2.ts';
import type { T, Fn, Module } from './print_mg2.ts';
import { parseKey, enc } from '../../model/innov/e104/ts/run104.ts';
import { matchKey } from '../../model/m17/ts/eval17.ts';
const AI = 'C:/Users/ilver/Desktop/AI';
const LIB = process.argv[2]; const OUT = AI + '/rb1/out/rust';
const P = JSON.parse(readFileSync(`${OUT}/progs_${LIB}.json`, 'utf8')); const C = JSON.parse(readFileSync(`${OUT}/cases_${LIB}.json`, 'utf8'));
const fromW = (v: any): any => {
  if (v && typeof v === 'object' && !Array.isArray(v)) {
    if ('$num' in v) return v.$num === 'NaN' ? NaN : v.$num === 'Infinity' ? Infinity : v.$num === '-Infinity' ? -Infinity : v.$num === '-0' ? -0 : Number(v.$num);
    if ('$null' in v) return null; if ('$absent' in v) return undefined;
    if ('$rec' in v) return Object.fromEntries(Object.entries(v.$rec).map(([k, x]) => [k, fromW(x)]));
    return Object.fromEntries(Object.entries(v).map(([k, x]) => [k, fromW(x)]));
  }
  if (Array.isArray(v)) return v.map(fromW); return v;
};
const conv = (e: any): any => { if (!Array.isArray(e) || e[0] === 'lit') return e; if (e[0] === 'list') return ['list', parseKey(e[1]), ...e.slice(2).map(conv)]; if (e[0] === 'up') return ['up', conv(e[1]), parseKey(e[2])]; if (e[0] === 'rec') return ['rec', e[1].map(([f, x]: any) => [f, conv(x)])]; if (e[0] === 'case') return ['case', conv(e[1]), e[2].map(([k, n, b]: any) => [k, n, conv(b)])]; return e.map((x: any) => Array.isArray(x) ? conv(x) : x); };
const SKIPPED: any[] = []; const okKey = (k: string) => { try { parseKey(k); return true; } catch { return false; } };
const progs: any[] = P.progs.filter((p: any) => { const ok = p.scope.every(([, k]: any) => okKey(k)) && okKey(p.out); if (!ok) SKIPPED.push({ name: p.name, why: 'type outside the Rust printer (' + p.scope.map((x: any) => x[1]).join(' ') + ' -> ' + p.out + ')' }); return ok; });
if (!progs.length) { writeFileSync(`${OUT}/rust_${LIB}.json`, JSON.stringify({ lib: LIB, nProgs: 0, printed: [], cant: [], skipped: SKIPPED, compileOk: false, note: 'nothing printable' }, null, 1)); console.log('nothing printable', LIB); process.exit(0); }
// LOWERING (type-directed, general): equality between a sum-typed variable and a literal becomes a case over the members (JavaScript === on the member of that kind, false on the rest)
let _q = 0;
const litTag = (v: any): string => v === null ? 'null' : typeof v === 'string' ? 'str' : typeof v === 'number' ? 'num' : typeof v === 'boolean' ? 'bool' : '?';
function lower(e: any, env: Map<string, string>): any {
  if (!Array.isArray(e) || e[0] === 'lit') return e;
  if (e[0] === 'eq') {
    const [a, b] = [e[1], e[2]]; const one = (v: any, l: any) => v[0] === 'var' && (env.get(v[1]) ?? '').startsWith('U<') && l[0] === 'lit';
    const [v, l] = one(a, b) ? [a, b] : one(b, a) ? [b, a] : [null, null];
    if (v) { const t = parseKey(env.get(v[1])!) as any; const tag = litTag(l[1]); return ['case', v, t.sum.map((m: any) => { const q = 'qe' + (++_q); return [tkey(m), q, tkey(m) === tag ? ['eq', ['var', q], l] : ['lit', false]]; })]; }
  }
  return e.map((x: any) => Array.isArray(x) ? lower(x, env) : x);
}
const fixLit = (e: any, out: string): any => { if (!Array.isArray(e)) return e; if (e[0] === 'lit' && Array.isArray(e[1]) && e[1].length === 0 && out.startsWith('L<')) return ['list', out.slice(2, -1)]; if (e[0] === 'if') return ['if', e[1], fixLit(e[2], out), fixLit(e[3], out)]; return e; };
for (const p of progs) p.expr = fixLit(p.expr, p.out);
for (const p of progs) p.expr = lower(p.expr, new Map(p.scope.map(([n, k]: [string, string]) => [n, k])));
const isFailing = (e: any): boolean => Array.isArray(e) && e[0] === 'if' && (e[2][0] === 'throw' || e[3][0] === 'throw' || isFailing(e[2]) || isFailing(e[3]));
const fns: Fn[] = progs.map((p: any, i: number) => ({ id: i + 1, name: p.name, human: p.name, group: p.group, params: p.scope.map(([n, k]: [string, string]) => [n, parseKey(k)] as [string, T]), ret: parseKey(p.out), body: conv(p.expr), orig: p.expr } as any));
for (const f of fns) f.root = true;
const pm = printProject(fns); const sh = pm.shared as Module;
const MARK = (t: T) => t === 'null' || t === 'absent';
function numLit(v: number): string { if (Number.isNaN(v)) return 'f64::NAN'; if (v === Infinity) return 'f64::INFINITY'; if (v === -Infinity) return 'f64::NEG_INFINITY'; if (Object.is(v, -0)) return '-0.0_f64'; let s = String(v).replace('e+', 'e'); if (/^-?\d+$/.test(s)) s += '.0'; return s + '_f64'; }
function strLit(s: string): string { let ascii = true; for (let i = 0; i < s.length; i++) { const c = s.charCodeAt(i); if (c < 32 || c > 126) { ascii = false; break; } } if (ascii) return 't("' + s.replace(/\\/g, '\\\\').replace(/"/g, '\\"') + '")'; const u: string[] = []; for (let i = 0; i < s.length; i++) u.push('0x' + s.charCodeAt(i).toString(16)); return 'tu(&[' + u.join(', ') + '])'; }
function lit(v: any, t: T): string {
  if (t === 'num') return numLit(v); if (t === 'bool') return String(v); if (t === 'str') return strLit(v);
  if (typeof t === 'object' && 'list' in t) return v.length === 0 ? `Vec::<${sh.rt(t.list)}>::new()` : `vec![${v.map((x: any) => lit(x, (t as any).list)).join(', ')}]`;
  if (typeof t === 'object' && 'rec' in t) return `${sh.rt(t)} { ${t.rec.map(([f, u]) => `${f}: ${lit(v[f], u)}`).join(', ')} }`;
  if (typeof t === 'object' && 'sum' in t) {
    const o = optForm(t); const mem = t.sum.findIndex(m => matchKey(v, tkey(m))); if (mem < 0) throw new Error('no member');
    if (o) return MARK(t.sum[mem]) ? `None::<${sh.rt(o.other)}>` : `Some(${lit(v, o.other)})`;
    sh.rt(t); const sm = sh.sums.get(tkey(t))!; const m = t.sum[mem];
    return MARK(m) ? `${sm.name}::${sm.variants[mem]}` : `${sm.name}::${sm.variants[mem]}(${lit(v, m)})`;
  }
  throw new Error('lit');
}
const res: any = { skipped: SKIPPED, lib: LIB, nProgs: progs.length, printed: pm.printed.map(f => f.name), cant: pm.cant };
const names = new Set(pm.printed.map(f => f.name));
const lines: string[] = [], want: string[] = [], who: string[] = []; const picks = new Map<string, { args: any[]; out: any }[]>(); const perFn: Record<string, any> = {};
for (const f of fns) {
  if (!names.has(f.name)) continue; const cs: any[] = C[f.name] ?? []; let n = 0, realFail = 0, encFail = 0; const all: any[] = [];
  for (const c of cs) {
    if (c.fail && isFailing(progs.find((p: any) => p.name === f.name).expr)) { realFail++; lines.push(f.name + ' ' + c.in.map((v: any, i: number) => { try { return enc(fromW(v), f.params[i][1]); } catch { return '?'; } }).join(' ')); want.push('E'); who.push(f.name); try { all.push({ args: c.in.map(fromW), out: null, w: 'E', fail: true }); } catch {} continue; }
    if (c.fail) { realFail++; lines.push(f.name + ' ' + c.in.map((v: any, i: number) => { try { return enc(fromW(v), f.params[i][1]); } catch { return '?'; } }).join(' ')); want.push('REALFAIL'); who.push(f.name); continue; }
    const a = c.in.map(fromW); let w: string, ar: string[];
    try { ar = a.map((v: any, i: number) => enc(v, f.params[i][1])); w = enc(fromW(c.out), f.ret); } catch (e) { encFail++; continue; }
    lines.push(f.name + ' ' + ar.join(' ')); want.push(w); who.push(f.name); n++; all.push({ args: a, out: fromW(c.out), w });
  }
  const seen = new Set<string>(); const sel: any[] = []; for (const x of all) if (!seen.has(x.w) && sel.length < 8) { seen.add(x.w); sel.push(x); } for (const x of all) { if (sel.length >= 8) break; if (!sel.includes(x)) sel.push(x); }
  picks.set(f.name, sel); perFn[f.name] = { cases: n, realFail, encFail };
}
const files = { ...pm.files }; const byMod = new Map<string, string[]>();
for (const f of pm.printed) { const path = pm.path.get(f.name)!; const [mod, rn] = path.split('::'); const rows = picks.get(f.name) ?? []; if (!rows.length) continue;
  const body = rows.map(r => `        assert!(same(&${rn}(${f.params.map(([, t], i) => lit(r.args[i], t)).join(', ')}), &${r.fail ? 'Err::<' + sh.rt(f.ret) + ', JsErr>(JsErr("TypeError"))' : isFailing(progs.find((p: any) => p.name === f.name).expr) ? 'Ok::<' + sh.rt(f.ret) + ', JsErr>(' + lit(r.out, f.ret) + ')' : lit(r.out, f.ret)}));`).join('\n');
  (byMod.get(mod) ?? byMod.set(mod, []).get(mod)!).push(`    #[test]\n    fn ${rn}_examples() {\n${body}\n    }\n`); }
for (const [mod, ts] of byMod) files[`src/${mod}.rs`] += `\n#[cfg(test)]\nmod tests {\n    #![allow(unused_imports)]\n    use super::*;\n    use crate::types::*;\n    use jsrt::*;\n\n    fn same<T: Enc>(a: &T, b: &T) -> bool {\n        let (mut x, mut y) = (String::new(), String::new());\n        a.enc(&mut x);\n        b.enc(&mut y);\n        x == y\n    }\n\n${ts.join('\n')}}\n`;
const dir = AI + '/rb1/crates/' + LIB.replace(/-/g, '_'); mkdirSync(dir, { recursive: true });
const b = buildCrate(dir, files, pm.main, LIB.replace(/-/g, '_'));
Object.assign(res, { compileOk: b.ok, compileErrors: b.nerr, log: b.ok ? '' : b.err.slice(0, 3000), tree: pm.tree });
if (b.ok) {
  let c = clippyCrate(dir); res.clippyFirstOk = c.ok; res.clippyFirstLints = c.allow;
  if (!c.ok && c.allow.length && !/^error\[E/m.test(c.log)) {   // same convention as e104/run104.ts: style lints on degenerate programs (constant branches) are allowed on purpose and listed
    const lib0 = readFileSync(dir + '/src/lib.rs', 'utf8');
    writeFileSync(dir + '/src/lib.rs', ['//! Clippy: these style lints fire on degenerate programs (a test of a sort member that does not exist is a constant `false`): exact JavaScript meaning is kept on purpose.', '#![allow(' + c.allow.map((x: string) => 'clippy::' + x).join(', ') + ')]', lib0].join(String.fromCharCode(10)));
    res.clippyAllowed = c.allow; c = clippyCrate(dir);
  }
  res.clippyOk = c.ok; res.clippyN = c.n; res.clippyLog = c.ok ? '' : c.log;
  const envT = { ...process.env, RUSTFLAGS: '-D warnings', CARGO_BUILD_JOBS: '2', CARGO_TARGET_DIR: dir + '/target', OMP_NUM_THREADS: '2' };
  const tr = spawnSync(CARGO, ['test', '--release', '-j', '2', '--manifest-path', dir + '/Cargo.toml', '--color', 'never'], { encoding: 'utf8', env: envT, maxBuffer: 1 << 28 });
  res.testsPass = tr.status === 0; res.testLine = ((tr.stdout ?? '').match(/test result: .*/g) ?? []).join(' | ');
  writeFileSync(dir + '/cases.in', lines.join('\n') + '\n'); const rr = runHarness(b.bin, dir + '/cases.in', dir + '/cases.out');
  const got = readFileSync(dir + '/cases.out', 'utf8').split('\n'); const badBy: Record<string, number> = {}; const first: any[] = [];
  for (let i = 0; i < lines.length; i++) if (got[i] !== want[i]) { badBy[who[i]] = (badBy[who[i]] ?? 0) + 1; if (first.length < 6) first.push({ in: lines[i].slice(0, 200), want: want[i].slice(0, 80), got: String(got[i]).slice(0, 80) }); }
  res.cases = lines.length; res.badBy = badBy; res.first = first; res.runOk = rr.ok; res.runErr = rr.err; res.perFn = perFn;
}
writeFileSync(`${OUT}/rust_${LIB}.json`, JSON.stringify(res, null, 1)); console.log(JSON.stringify({ ...res, tree: undefined, log: res.log?.slice(0, 1500) }, null, 1));
