// src1/ts/check.ts: CHECK the lifted graph against the REAL code. (1) whole function on fresh inputs (random + literals of the module + object fields used in the source + mutation),
// (2) every sub-part on its recorded intermediate values (probes: conditions, local calls, loop rounds). Writes out/check_<lib>.json and out/cases_<lib>.json (inputs + real outputs for Rust).
import { readFileSync, writeFileSync, existsSync } from 'node:fs';
import { createRequire } from 'node:module';
import path from 'node:path';
import { builtinModules } from 'node:module';
import { Real, libDir, LIBS, ser, timedCall, resetRandom } from './real.ts';
import { Interp } from './interp.ts';
import { toWire } from './wire.ts';
const req = createRequire(import.meta.url); const ts = req('typescript');
const only = process.argv[2]; const NIN = Number(process.env.NIN ?? 500);
// ---- random
function rng(seed: number) { let s = seed >>> 0 || 1; const r = () => { s ^= s << 13; s >>>= 0; s ^= s >>> 17; s ^= s << 5; s >>>= 0; return s / 4294967296; }; return { r, int: (n: number) => Math.floor(r() * n), pick: <T,>(a: T[]): T => a[Math.floor(r() * a.length)] }; }
type R = ReturnType<typeof rng>;
const NUMS = [0, 1, -1, 2, 3, 4, 5, 7, 10, 16, 31, 32, 50, 60, 100, 127, 128, 255, 256, 1000, 0.5, -0.5, 1.5, 2.5, 0.1, 1e-7, 1e9, 2 ** 31, 2 ** 32, 2 ** 53, 1e21, NaN, Infinity, -Infinity, -0, 90, 180, -90, -180, 360, 12.345, 100.5];
const CH = ['a', 'b', 'c', 'x', 'y', 'z', 'A', 'Z', ' ', '  ', '\t', '\n', '\r\n', '-', '_', '.', ',', ';', ':', '=', '"', "'", '\\', '/', '%', '0', '1', '9', 'é', '😀', '​', '*', '?', '[', ']', '{', '}', '(', ')', '|', '&', '<', '>', '#', '$', '~', '@', '+', '!', '`', '^'];
type Lits = { strs: string[]; nums: number[]; keys: string[] };
function litsOf(sfs: any[], node: any | null): Lits {
  const strs = new Set<string>(), nums = new Set<number>(), keys = new Set<string>();
  const vis = (n: any) => {
    if (ts.isStringLiteral(n) || ts.isNoSubstitutionTemplateLiteral(n)) { if (n.text.length <= 24) strs.add(n.text); }
    else if (ts.isTemplateHead(n) || ts.isTemplateMiddle(n) || ts.isTemplateTail(n)) { if (n.text && n.text.length <= 24) strs.add(n.text); }
    else if (ts.isNumericLiteral(n)) nums.add(Number(n.text));
    else if (ts.isRegularExpressionLiteral(n)) { const m = /^\/(.*)\/([a-z]*)$/s.exec(n.text); if (m) for (const p of m[1].split(/[\\|()\[\]{}*+?^$.]+/)) if (p && p.length <= 12) strs.add(p); for (const c of m[1]) if (!/[\\()\[\]{}*+?^$|]/.test(c)) strs.add(c); }
    else if (ts.isPropertyAccessExpression(n)) keys.add(n.name.text);
    else if (ts.isPropertyAssignment(n) && (ts.isIdentifier(n.name) || ts.isStringLiteral(n.name))) keys.add(n.name.text);
    ts.forEachChild(n, vis);
  };
  for (const sf of sfs) vis(node ?? sf);
  return { strs: [...strs], nums: [...nums].flatMap(x => [x, x + 1, x - 1]), keys: [...keys].filter(k => k !== 'length' && k !== 'prototype') };
}
// ---- regex-aware generator: strings that MATCH the regexes found in the source (valid semver, quoted pairs, ...)
function genFromRegex(src: string, R: R): string {
  let i = 0;
  const hexc = (n: number) => { const h = String.fromCharCode(parseInt(src.slice(i, i + n), 16)); i += n; return h; };
  const esc = (e: string): string => { if (e === 'n') return '\n'; if (e === 't') return '\t'; if (e === 'r') return '\r'; if (e === 'x') return hexc(2); if (e === 'u') return hexc(4); return e; };
  const classPick = (): string => {
    i++; let neg = false; if (src[i] === '^') { neg = true; i++; }
    const cs: string[] = [];
    while (i < src.length && src[i] !== ']') {
      let c = src[i++];
      if (c === '\\') { const e = src[i++]; if (e === 'd') { cs.push(...'0123456789'); continue; } if (e === 'w') { cs.push(...'aZ_09'); continue; } if (e === 's') { cs.push(' ', '\t', '\n'); continue; } c = esc(e); }
      if (src[i] === '-' && src[i + 1] !== ']' && i + 1 < src.length) { i++; let h = src[i++]; if (h === '\\') h = esc(src[i++]); const a = c.charCodeAt(0), b = h.charCodeAt(0); for (let k = 0; k < 3; k++) cs.push(String.fromCharCode(a + R.int(Math.max(1, Math.min(b - a + 1, 400))))); cs.push(c, h); }
      else cs.push(c);
    }
    i++;
    if (neg) { const bad = new Set(cs); const ok = [...'a1 -_.,;:=\'"\\x\n'].filter(x => !bad.has(x)); return ok.length ? R.pick(ok) : 'q'; }
    return cs.length ? R.pick(cs) : 'a';
  };
  const atom = (): string => {
    const c = src[i];
    if (c === '(') { i++; if (src[i] === '?') { if (src[i + 1] === ':') i += 2; else if (src[i + 1] === '=' || src[i + 1] === '!') { i += 2; alt(); i++; return ''; } } const r = alt(); i++; return r; }
    if (c === '[') return classPick();
    if (c === '.') { i++; return R.pick(['a', 'b', ' ', '1', '-']); }
    if (c === '^' || c === '$') { i++; return ''; }
    if (c === '\\') { i++; const e = src[i++]; if (e === 'd') return String(R.int(10)); if (e === 'w') return R.pick([...'aZ_09']); if (e === 's') return R.pick([' ', '\t', '\n']); if (e === 'S' || e === 'D') return 'x'; if (e === 'W') return '-'; if (e === 'b' || e === 'B') return ''; return esc(e); }
    i++; return c;
  };
  const seq = (): string => {
    let out = '';
    while (i < src.length && src[i] !== '|' && src[i] !== ')') {
      const a0 = i; const first = atom(); let min = 1, max = 1; const q = src[i];
      if (q === '*') { min = 0; max = 3; i++; } else if (q === '+') { min = 1; max = 3; i++; } else if (q === '?') { min = 0; max = 1; i++; }
      else if (q === '{') { const m = /^\{(\d+)(,(\d*))?\}/.exec(src.slice(i)); if (m) { min = +m[1]; max = m[2] ? (m[3] ? +m[3] : min + 2) : min; i += m[0].length; } }
      if (src[i] === '?') i++;
      const n = min + R.int(Math.min(4, max - min) + 1);
      if (min === 1 && max === 1) { out += first; continue; }
      const save = i; let acc = ''; for (let k = 0; k < n; k++) { i = a0; acc += atom(); } i = save; out += acc;
    }
    return out;
  };
  const alt = (): string => { const all = [seq()]; while (src[i] === '|') { i++; all.push(seq()); } return R.pick(all); };
  try { return alt(); } catch { return ''; }
}
function regexesOf(sfs: any[]): string[] { const out: string[] = []; const vis = (n: any) => { if (ts.isRegularExpressionLiteral(n)) { const m = /^\/(.*)\/([a-z]*)$/s.exec(n.text); if (m) out.push(m[1]); } else if (ts.isNewExpression(n) && n.expression.getText() === 'RegExp' && n.arguments?.[0] && ts.isStringLiteral(n.arguments[0])) out.push((n.arguments[0] as any).text); ts.forEachChild(n, vis); }; for (const sf of sfs) vis(sf); return out; }
class Foo { x = 1; }
let RICH = true;
function richValue(R: R, L: Lits): any {
  const k0 = L.keys.length ? L.keys : ['a'];
  switch (R.int(14)) {
    case 0: return new Date(R.pick([0, 1e12, NaN, 86400000]));
    case 1: return new RegExp(R.pick(['a', '^x$', '\\d+']), R.pick(['', 'g', 'i']));
    case 2: { const o = new Foo(); (o as any)[R.pick(k0)] = 1; return o; }
    case 3: { const o = Object.create(null); o[R.pick(k0)] = genStr(R, L); return o; }
    case 4: { const a = new Array(3); a[1] = 'x'; return a; }
    case 5: return Uint8Array.from([1, 2, 3]);
    case 6: return new String(genStr(R, L)); case 7: return new Number(R.int(5)); case 8: return new Boolean(R.r() < 0.5);
    case 9: return new Map([[1, 2]]); case 10: return new Set([1, 2]);
    case 11: return function () { return 1; };
    case 12: return new Error(genStr(R, L));
    default: return { [R.pick(k0)]: { toString() { return 'ts'; } } };
  }
}
const isWire = (v: any, d = 0): boolean => {
  if (d > 6) return true;
  if (v === null || v === undefined || typeof v !== 'object') return typeof v !== 'function' && typeof v !== 'bigint' && typeof v !== 'symbol';
  if (Array.isArray(v)) return Object.keys(v).length === v.length && v.every((x, i) => i in v && isWire(x, d + 1));
  if (v instanceof Date || v instanceof RegExp) return true;
  if (v instanceof Error) return false;
  const p = Object.getPrototypeOf(v); if (p !== Object.prototype) return false;
  return Object.keys(v).every(k => isWire(v[k], d + 1));
};
const stubMk: Record<string, () => ((...a: any[]) => any)> = { id: () => (x: any) => x, bang: () => (x: any) => String(x) + '!', zero: () => () => 0, yes: () => () => true };
const stubs = stubMk;
function genStr(R: R, L: Lits): string {
  const k = R.r(); const n = k < 0.15 ? 0 : 1 + R.int(5); let s = '';
  for (let i = 0; i < n; i++) { const u = R.r(); s += u < 0.35 && L.strs.length ? R.pick(L.strs) : u < 0.5 ? R.pick(CH) + R.pick(CH) : R.pick(CH); }
  if (R.r() < 0.1) s = s + s; return s;
}
function genNum(R: R, L: Lits): number { const u = R.r(); if (u < 0.4) return R.pick(NUMS); if (u < 0.55 && L.nums.length) return R.pick(L.nums); if (u < 0.75) return R.int(41) - 20; if (u < 0.85) return (R.r() - 0.5) * Math.pow(10, R.int(8) - 2); return R.int(2000) / 10 - 100; }
function genAny(R: R, L: Lits, d: number): any {
  if (RICH && d === 0 && R.r() < 0.08) return richValue(R, L);
  const u = R.int(d > 1 ? 7 : 11);
  switch (u) { case 0: return undefined; case 1: return null; case 2: return genNum(R, L); case 3: return genStr(R, L); case 4: return R.r() < 0.5; case 5: return genStr(R, L); case 6: return genNum(R, L);
    case 7: case 8: return Array.from({ length: R.int(4) }, () => genAny(R, L, d + 1));
    default: { const o: any = {}; const ks = L.keys.length ? L.keys : ['a', 'b']; for (let i = R.int(4); i > 0; i--) o[R.pick(ks)] = genAny(R, L, d + 1); return o; } }
}
function genObj(R: R, L: Lits, d = 0): any { const o: any = {}; const ks = L.keys.length ? L.keys : ['a', 'b']; const n = R.r() < 0.15 ? 0 : 1 + R.int(Math.min(4, ks.length)); for (let i = 0; i < n; i++) o[R.pick(ks)] = genAny(R, L, d + 1); return o; }
function gen(sort: any, R: R, L: Lits, wild: boolean): any {
  if (wild && R.r() < 0.12) return genAny(R, L, 1);
  if (sort === 'num') return genNum(R, L); if (sort === 'str') return genStr(R, L); if (sort === 'bool') return R.r() < 0.5;
  if (sort === 'null') return null; if (sort === 'absent') return undefined;
  if (sort === 'fn') return R.pick(Object.keys(stubs));  // name; resolved to a real stub below
  if (sort === 'any' || (typeof sort === 'object' && 'union' in sort)) return genAny(R, L, 0);
  if (typeof sort === 'object' && 'list' in sort) return Array.from({ length: R.r() < 0.2 ? 0 : 1 + R.int(5) }, () => gen(sort.list, R, L, false));
  if (typeof sort === 'object' && 'rec' in sort) return genObj(R, L);
  return genAny(R, L, 0);
}
function clone(v: any, seen = new Map()): any {
  if (typeof v === 'function') { const f = function (this: any, ...a: any[]) { return v.apply(this, a); }; return f; }
  if (v === null || typeof v !== 'object') return v; if (seen.has(v)) return seen.get(v);
  if (Array.isArray(v)) { const a: any[] = new Array(v.length); seen.set(v, a); for (const k of Object.keys(v)) a[k as any] = clone(v[k], seen); return a; }
  let o: any;
  if (v instanceof Map) { o = new Map(); seen.set(v, o); for (const [k, x] of v) o.set(clone(k, seen), clone(x, seen)); }
  else if (v instanceof Set) { o = new Set(); seen.set(v, o); for (const x of v) o.add(clone(x, seen)); }
  else if (v instanceof Date) { o = new Date(v.getTime()); seen.set(v, o); }
  else if (v instanceof RegExp) { o = new RegExp(v.source, v.flags); o.lastIndex = v.lastIndex; seen.set(v, o); }
  else if (ArrayBuffer.isView(v)) { o = (v as any).slice(); seen.set(v, o); }
  else if (v instanceof Error) { o = new (v.constructor as any)(v.message); seen.set(v, o); }
  else { const p = Object.getPrototypeOf(v); o = p === null ? Object.create(null) : (p === Object.prototype ? {} : Object.create(p)); seen.set(v, o); }
  if (!ArrayBuffer.isView(v)) for (const k of Object.keys(v)) o[k] = clone(v[k], seen);
  return o;
}
const ENGINE = /is not a function|Cannot read propert|Cannot set propert|is not iterable|is not defined|Cannot convert|Invalid array length|Invalid string length|Invalid regular expression|Maximum call stack|is not a constructor|Cannot destructure|Reduce of empty array|Invalid count value|Invalid time value|toString\(\) radix|Cannot create property|Cannot assign to read only|Cannot use .in. operator to search for/;
function same(a: any, b: any, d = 0): boolean {
  if (typeof a === 'number') return typeof b === 'number' && Object.is(a, b);
  if (a === null || typeof a !== 'object') return typeof a === 'function' ? typeof b === 'function' : a === b;
  if (b === null || typeof b !== 'object' || d > 1000) return false;
  if (a instanceof Error || b instanceof Error) return a instanceof Error && b instanceof Error && a.name === b.name && (a.message === b.message || (ENGINE.test(a.message) && ENGINE.test(b.message)));
  if (a instanceof RegExp || b instanceof RegExp) return String(a) === String(b);
  if (Array.isArray(a) !== Array.isArray(b)) return false;
  const ka = Object.keys(a), kb = Object.keys(b); if (ka.length !== kb.length) return false;
  for (let i = 0; i < ka.length; i++) if (ka[i] !== kb[i] || !same(a[ka[i]], b[kb[i]], d + 1)) return false; return true;
}
function resolveStubs(args: any[], sorts: any[]): any[] { return args.map((a, i) => (sorts[i] === 'fn' && typeof a === 'string') ? (stubMk[a] ?? stubMk.id)() : a); }
// ---- run one call: returns {ok, v, args(after)} or {thrown}
function runCall(f: any, args: any[], sorts: any[]): { hang?: boolean; thrown?: any; v?: any; after: any[] } {
  const a = resolveStubs(clone(args), sorts);
  try { const v = timedCall(f, a, 250); return { v, after: a }; } catch (e: any) { if (e && (e.code === 'ERR_SCRIPT_EXECUTION_TIMEOUT' || /timed out/i.test(String(e.message)))) return { hang: true, after: a }; return { thrown: e, after: a }; }
}
function runInterp(f: any, args: any[], sorts: any[]): { thrown?: any; v?: any; after: any[]; limit?: boolean } {
  const a = resolveStubs(clone(args), sorts);
  try { const v = f(...a); return { v, after: a }; } catch (e: any) { if (e instanceof Error && /step limit/.test(e.message)) return { thrown: e, after: a, limit: true }; return { thrown: e, after: a }; }
}
const sameOut = (x: any, y: any) => (x.thrown !== undefined || y.thrown !== undefined) ? (x.thrown !== undefined && y.thrown !== undefined && same(x.thrown, y.thrown)) : (same(x.v, y.v) && same(x.after, y.after));
// ---- deps of a unit (black boxes): non-local require / import
function depsOf(real: Real, lib: string, files: string[], sfs: any[], names: Record<string, any>): Record<string, any> {
  const out: Record<string, any> = {};
  const loadDep = (spec: string) => { const bare = spec.replace(/^node:/, ''); if (builtinModules.includes(bare)) return createRequire(import.meta.url)(bare); const f = real.resolvePkg(spec); if (!f) throw new Error('missing dependency ' + spec); return real.load(f, false).exports; };
  for (const sf of sfs) for (const st of sf.statements) {
    if (ts.isVariableStatement(st)) for (const d of st.declarationList.declarations) {
      let ini = d.initializer; if (!ini) continue; let member: string | null = null;
      if (ts.isPropertyAccessExpression(ini)) { member = ini.name.text; ini = ini.expression; }
      if (ts.isCallExpression(ini) && ts.isIdentifier(ini.expression) && ini.expression.text === 'require' && ts.isStringLiteral(ini.arguments[0]) && ts.isIdentifier(d.name)) { try { const m = loadDep(ini.arguments[0].text); out[d.name.text] = member ? m[member] : m; } catch { } }
    }
  }
  return out;
}
const rows: any[] = []; const summary: any = {};
const real = new Real(false), realP = new Real(true);
for (const lib of LIBS) {
  if (only && lib.name !== only) continue;
  const L = JSON.parse(readFileSync(`out/lift_${lib.name}.json`, 'utf8'));
  const allFiles: string[] = [...lib.files, ...(L.extra ?? [])];
  const sfs = allFiles.map((rel: string) => ts.createSourceFile(rel, readFileSync(libDir(lib.name) + '/' + rel, 'utf8'), ts.ScriptTarget.Latest, true, ts.ScriptKind.JS));
  const sortsByKey: Record<string, any[]> = {};
  const itf = `../rb1/out/mg1/items_${lib.name}.jsonl`;
  if (existsSync(itf)) for (const l of readFileSync(itf, 'utf8').split('\n')) if (l.trim()) { const d = JSON.parse(l); sortsByKey[d.file + '::' + d.name] = d.scope.map((x: any) => x[1]); }
  const cases: any = {}; const libRows: any[] = [];
  // interpreters: one per unit; fn names set for the probed real loader
  const interps: any[] = L.units.map((u: any) => { const fnN = new Set<string>(Object.keys(u.fns)); const deps = depsOf(real, lib.name, u.files, u.files.map((f: string) => sfs[allFiles.indexOf(f)]), u.mod.names); resetRandom(); const I = new Interp(u.fns, u.mod.items, deps, u.mod.strict); return { u, I, fnN }; });
  for (const p of interps) for (const n of p.fnN) realP.fnNames.add(n);
  for (const inv of L.inv) {
    const row: any = { lib: lib.name, file: inv.file, name: inv.name, nparams: inv.params.length, exported: inv.exported, lifted: inv.lifted, why: inv.why };
    libRows.push(row); if (!inv.lifted) continue;
    const un = interps.find(p => p.u.files.includes(inv.file))!; const fnIR = un.u.fns[inv.name];
    const rf = real.getFn(lib.name, inv.file, inv.name); const rpf = realP.getFn(lib.name, inv.file, inv.name, true); const itf2 = un.I.menv[inv.name];
    if (typeof rf !== 'function' || typeof itf2 !== 'function') { row.check = 'no-real-function'; continue; }
    const fnNode = null; const Lits = litsOf(sfs, null); { const RR = rng(77 + inv.name.length); for (const rg of regexesOf(sfs)) for (let k = 0; k < 6; k++) { const g = genFromRegex(rg, RR); if (g.length <= 40) { Lits.strs.push(g); Lits.strs.push(g + genStr(RR, Lits)); Lits.strs.push(genStr(RR, Lits) + g); } } }
    const sorts = sortsByKey[inv.file + '::' + inv.name] ?? inv.params.map(() => 'any');
    const np = Math.max(inv.params.length, sorts.length);
    const R = rng(1234567 + inv.name.length * 7 + inv.params.length);
    const inputs: any[][] = []; const seen = new Set<string>();
    const push = (a: any[]) => { const k = ser(a); if (!seen.has(k)) { seen.add(k); inputs.push(a); } };
    for (let i = 0; i < NIN * 3 && inputs.length < NIN; i++) push(Array.from({ length: np }, (_, j) => gen(sorts[j] ?? 'any', R, Lits, true)));
    // mutation round: perturb the inputs the real function accepts
    const sigSeen = new Set<string>(); const base: any[][] = [];
    for (const a of inputs) { const rr0 = runCall(rf, a, sorts); if (rr0.hang) continue; const sg = rr0.thrown !== undefined ? 'T' + (rr0.thrown?.name ?? '') : ser(rr0.v).slice(0, 60); if (!sigSeen.has(sg) || base.length < 20) { sigSeen.add(sg); base.push(a); } if (base.length >= 120) break; }
    for (let i = 0; i < 400 && inputs.length < NIN + 400; i++) { const b = clone(base[R.int(base.length || 1)] ?? []); if (!b.length) break; const j = R.int(b.length); const sj = sorts[j] ?? 'any'; b[j] = typeof b[j] === 'string' && R.r() < 0.6 ? b[j] + R.pick(Lits.strs.length ? Lits.strs : CH) + (R.r() < 0.5 ? R.pick(CH) : '') : gen(sj, R, Lits, true); push(b); }
    let n = 0, bad = 0, hang = 0, lim = 0, pbad = 0, pn = 0; let first: any = null, pfirst: any = null; const cs: any[] = [];
    let prevA: any = null;
    for (const a of inputs) {
      const s0 = process.env.DUMPBAD ? JSON.stringify(a) : ''; const rr = runCall(rf, a, sorts); if (process.env.DUMPBAD && JSON.stringify(a) !== s0) { const cl = clone(a); const sc = JSON.stringify(cl); console.log('MUTATED-BY-REAL', s0.slice(0, 120), '| clone-eq-before:', sc === s0, '| now', JSON.stringify(a).slice(0, 120), a === inputs.find(x => x === a), a[0] === cl[0], Object.prototype.toString.call(a[0]), a[0]?.constructor?.name, typeof a[0], Object.getOwnPropertyNames(Object.getPrototypeOf(a[0]) ?? {}).slice(0, 8)); } if (rr.hang) { hang++; continue; }
      un.I.steps = 0; const ii = runInterp(itf2, a, sorts); n++;
      if (ii.limit) { lim++; n--; continue; }
      if (!sameOut(rr, ii)) { bad++; if (process.env.DUMPBAD) console.log('PREV', ser(prevA), 'JSON', JSON.stringify(a), 'RV', JSON.stringify(rr.v), Object.keys(a[0] ?? {}), typeof a[0]); if (process.env.DUMPBAD) { const again = runCall(rf, a, sorts); console.log('AGAIN', again.thrown !== undefined ? 'throw' : ser(again.v), 'orig args', ser(a)); } if (process.env.DUMPBAD) console.log('BAD', ser(a), '|real', rr.thrown !== undefined ? 'throw ' + ser(rr.thrown) : ser(rr.v), '|after', ser(rr.after), '|conc', ii.thrown !== undefined ? 'throw ' + ser(ii.thrown) : ser(ii.v), ser(ii.after)); if (!first) first = { in: ser(a), real: rr.thrown !== undefined ? 'throw ' + ser(rr.thrown) : ser(rr.v) + ' after ' + ser(rr.after), concept: ii.thrown !== undefined ? 'throw ' + ser(ii.thrown) : ser(ii.v) + ' after ' + ser(ii.after) }; }
      prevA = a;
      // sub-part check on recorded intermediate values (probes)
      if (pn < 150) {
        realP.events = []; realP.on = true; const r2 = runCall(rpf, a, sorts); realP.on = false; const ev1 = realP.events; if (r2.hang) continue;
        const ev2: [string, string][] = []; un.I.P = (k: string, v: any) => { ev2.push([k, ser(v)]); }; un.I.steps = 0; runInterp(itf2, a, sorts); un.I.P = null; pn++;
        const e1 = JSON.stringify(ev1), e2 = JSON.stringify(ev2);
        if (e1 !== e2) { pbad++; if (!pfirst) { let i = 0; while (i < ev1.length && i < ev2.length && ev1[i][0] === ev2[i][0] && ev1[i][1] === ev2[i][1]) i++; pfirst = { in: ser(a), at: i, real: ev1[i], concept: ev2[i], n1: ev1.length, n2: ev2.length }; } }
      }
      if (cs.length < 400 && a.every(isWire)) cs.push({ in: a.map((x, i) => sorts[i] === 'fn' && typeof x === 'string' ? { f: x } : toWire(x)), out: rr.thrown !== undefined ? { throw: toWire(rr.thrown) } : toWire(rr.v), after: toWire(rr.after) });
    }
    row.initErrors = un.I.initErrors.slice(0, 3);
    row.check = bad === 0 && n > 0 ? 'ok' : bad > 0 ? 'MISMATCH' : 'no-inputs'; row.n = n; row.bad = bad; row.hang = hang; row.limit = lim; row.first = first; row.probe_n = pn; row.probe_bad = pbad; row.probe_first = pfirst;
    row.nthrow = cs.filter(c => c.out && c.out.throw !== undefined).length; row.nconcepts = L.units.find((u: any) => u.files.includes(inv.file)).graphs[inv.name].nodes.length;
    if (process.env.DUMPBAD) console.log('PROTO', Object.getOwnPropertyNames(Object.prototype).filter(k => !['constructor','__defineGetter__','__defineSetter__','hasOwnProperty','__lookupGetter__','__lookupSetter__','isPrototypeOf','propertyIsEnumerable','toString','valueOf','__proto__','toLocaleString'].includes(k)), Object.getOwnPropertyNames(Array.prototype).filter(k => /^\d+$|undefined/.test(k)));
    cases[inv.file + '::' + inv.name] = { sorts, cases: cs };
    console.log(lib.name, inv.name, row.check, 'n=' + n, 'bad=' + bad, 'probe=' + pn + '/' + pbad, 'hang=' + hang, first ? JSON.stringify(first).slice(0, 200) : '');
  }
  writeFileSync(`out/check_${lib.name}.json`, JSON.stringify(libRows)); writeFileSync(`out/cases_${lib.name}.json`, JSON.stringify(cases));
}
