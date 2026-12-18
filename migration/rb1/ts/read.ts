// mg1/ts/read.ts: MG1 READ. Per library: inventory -> typed parameter inference -> GOOD typed probes (+ literal-aimed + edge) -> table (item in the
// data_night wire format) with a time limit on every call. Dependencies (other packages, node built-ins) are run as black boxes and recorded as concepts.
// usage: node read.ts LIB MODE      MODE = mg1 (typed, deps followed, time limit) | ft1like (all params 'any', no deps followed: the old READ's behaviour, ablation)
import { writeFileSync, mkdirSync, appendFileSync, existsSync, unlinkSync } from 'node:fs';
import { createRequire } from 'node:module';
import { LIBS, inventory, getFn, inferTypes, timed, AI, missing } from './lib.ts';
import type { FnInfo } from './lib.ts';
import { toW, rng, Fail, sampleSort, STUBS } from '../../data_night/reader/model/real4/r2/spec2.ts';
import { mkFnBox } from '../../data_night/reader/model/real4/r2/fnbox.ts';
const req = createRequire(import.meta.url);
const LIB = process.argv[2]; const MODE = process.argv[3] ?? 'mg1'; const TYPED = MODE !== 'ft1like';
const OUT = `${AI}/rb1/out/${MODE}`; mkdirSync(OUT, { recursive: true });
const BUILTIN_T: Record<string, PT[]> = { 'util.inspect': ['any'], 'util.format': ['str', 'any'], 'util.isDeepStrictEqual': ['any', 'any'], 'path.join': ['str', 'str'], 'path.basename': ['str'], 'path.dirname': ['str'], 'path.extname': ['str'] };
const NPROBE = Number(process.env.MG1_NPROBE ?? 500), MAXROWS = 40, MAXGOOD = 30;

// ---------- literals of a function's own source ----------
function lits(src: string): { S: string[]; N: number[] } {
  const S = new Set<string>(), N = new Set<number>();
  for (const m of src.matchAll(/'((?:[^'\\\n]|\\.)*)'|"((?:[^"\\\n]|\\.)*)"/g)) { const s = (m[1] ?? m[2]).replace(/\\n/g, '\n').replace(/\\t/g, '\t').replace(/\\u([0-9a-fA-F]{4})/g, (_, h) => String.fromCharCode(parseInt(h, 16))); if (s.length <= 12) S.add(s); for (const c of s.slice(0, 6)) S.add(c); }
  for (const m of src.matchAll(/\/((?:[^/\n\\[]|\\.|\[(?:[^\]\\]|\\.)*\])+)\/[gimsuy]*/g)) { for (const c of new Set(m[1].replace(/\\[a-zA-Z]|[\\[\]()*+?|^$]/g, ''))) S.add(c); if (/\\d/.test(m[1])) S.add('7'); if (/\\s/.test(m[1])) S.add(' '); if (/\\w/.test(m[1])) S.add('a'); }
  for (const m of src.matchAll(/(?<![\w.])-?\d+(?:\.\d+)?/g)) N.add(Number(m[0]));
  return { S: [...S].filter(s => s.length <= 12).slice(0, 40), N: [...N].slice(0, 30) };
}
// ---------- value pools per type ----------
const STR0 = ['', 'a', 'b', 'ab', 'abc', 'abcd', 'hello', 'Hello World', ' a ', 'a b', '5', '12', '-3', '0', '3.5', '007', '-007', 'z', 'A', 'night', 'nacht', 'foo', 'bar', 'a-b', 'x,y', 'a=1', 'aa', 'abca', '1-5', '1..5', '-5', '10', 'a1', '[s]', '\n'];
const NUM0 = [0, 1, -1, 2, 3, 5, 10, 0.5, -2.5, 7, 100, 255, 1000, 4, 6, 8, 9, 20, 12.5];
const NUMEDGE = [NaN, Infinity, -Infinity, -0];
const LSTR0 = [[], ['a'], ['a', 'b'], ['ab', 'abc'], ['b', 'a'], ['a', 'a'], ['', 'a'], ['abc', 'abd', 'b'], ['x'], ['1', '2']];
const LNUM0 = [[], [1], [1, 2, 3], [3, 1, 2], [0], [-1, 5], [1, 1], [5, 5, 5, 2], [2, 4], [10, 20, 30]];
type PT = any;
function poolOf(t: PT, L: { S: string[]; N: number[] }, fields: string[], R: any, d = 0, ft: Record<string, any> = {}): any[] {
  if (t === 'str') return [...L.S, ...L.S, ...STR0, ...L.S.map(s => s + s), ...L.S.map(s => 'x' + s)];
  if (t === 'num') return [...L.N.flatMap(n => [n, n + 1, n - 1]), ...NUM0, ...NUM0, ...L.N, ...NUMEDGE];
  if (t === 'bool') return [true, false];
  if (t === 'null') return [null]; if (t === 'absent') return [undefined];
  if (t === 'fn') return STUBS.map(s => ({ $stub: s }));
  if (t === 'map') return [{ $map: [] }, { $map: [['a', 1], ['b', 2]] }, { $map: [[1, 'x']] }]; if (t === 'set') return [{ $set: [] }, { $set: [1, 2] }, { $set: ['a'] }]; if (t === 'big') return [{ $big: '1' }, { $big: '0' }];
  if (t === 'cls') return [{ $cls: 1 }];
  if (typeof t === 'object' && 'list' in t) {
    if (t.list === 'str') return [...LSTR0, ...L.S.slice(0, 4).map(s => [s]), ...L.S.slice(0, 4).map(s => [s, 'a'])];
    if (t.list === 'num') return [...LNUM0, ...L.N.slice(0, 4).map(n => [n]), ...L.N.slice(0, 4).map(n => [n, 1])];
    return [...LSTR0, ...LNUM0, [1, 'a'], [[1], [2]], [null], [true, false], [undefined, 1]];
  }
  if (typeof t === 'object' && 'rec' in t) {
    const vs = [true, false, 'x', 'a', 1, 0, 2, null, undefined, '', ...L.S.slice(0, 5), ...L.N.slice(0, 5)]; const out: any[] = [{}, { a: 1 }, { a: 1, b: 'x' }];
    for (let i = 0; i < 50; i++) { const o: any = {}; const ks = fields.length ? fields : ['a', 'b']; for (const f of ks) if (R.r() < 0.75) { const fp = ft[f] ? poolOf(ft[f], L, [], R, d + 1) : vs; o[f] = R.r() < 0.15 ? R.pick(vs) : R.pick(fp); } out.push(o); }
    return out;
  }
  if (typeof t === 'object' && 'union' in t) return t.union.flatMap((u: PT) => poolOf(u, L, fields, R, d + 1, ft));
  // any
  return [...poolOf('str', L, fields, R).slice(0, 40), ...poolOf('num', L, fields, R).slice(0, 30), true, false, null, undefined, ...LSTR0.slice(0, 4), ...LNUM0.slice(0, 4), ...poolOf({ rec: [] }, L, fields, R).slice(0, 8), { $stub: { k: 'id' } }, { $stub: { k: 'const', v: true } }, { $map: [] }, { $map: [['a', 1]] }, { $set: [] }, { $set: [1, 2] }, { $big: '1' }, { $cls: 1 }, { a: 1, b: 'x' }, { a: 0, b: '' }];
}
const ANY13 = ['num', 'str', 'bool', 'null', 'absent', { list: 'num' }, { list: 'str' }, { rec: [['a', 'num'], ['b', 'str']] }, 'fn', 'cls', 'map', 'set', 'big'];
const wideAny = { union: ANY13 };
function outType(vals: any[]): any {
  const tag = (v: any): string => v === null ? 'null' : v === undefined ? 'absent' : typeof v === 'number' ? 'num' : typeof v === 'string' ? 'str' : typeof v === 'boolean' ? 'bool' : Array.isArray(v) ? 'list' : (v && typeof v === 'object' && ('$map' in v)) ? 'map' : (v && typeof v === 'object' && ('$set' in v)) ? 'set' : (v && typeof v === 'object' && ('$stub' in v || '$fn' in v)) ? 'fn' : 'rec';
  const tags = new Set(vals.map(tag)); if (tags.size === 1) {
    const t = [...tags][0];
    if (t === 'list') { const et = new Set(vals.flat().map(tag)); if (et.size === 0) return { list: 'num' }; if (et.size === 1 && ['num', 'str'].includes([...et][0])) return { list: [...et][0] }; return { list: 'any' }; }
    if (t === 'rec') return { rec: [] };
    return t;
  }
  return 'any';
}
const stableKey = (v: any) => JSON.stringify(toW(v));
function sortsOf(types: PT[]): any[] { return types.map(t => widenAnyList(t)); }
function widenAnyList(t: PT): any { if (t === 'any') return wideAny; if (t && typeof t === 'object' && 'list' in t) return { list: t.list === 'any' ? wideAny : t.list }; if (t && typeof t === 'object' && 'union' in t) return { union: t.union.map(widenAnyList) }; return t; }

// ---- is a wire value INSIDE the sort the net/realiser works in? (mirror of lib/sorts.py inkey; rows outside are dropped later, so they are not chosen here)
const isNumW = (w: any) => typeof w === 'number' || (w && typeof w === 'object' && '$num' in w);
function inAny(w: any, depth = 0): boolean {
  if (typeof w === 'string' || typeof w === 'boolean' || isNumW(w)) return true;
  if (Array.isArray(w)) return w.every(isNumW) || w.every((x: any) => typeof x === 'string');
  if (w && typeof w === 'object') {
    if ('$null' in w || '$absent' in w || '$stub' in w || '$fn' in w || '$cls' in w || '$map' in w || '$set' in w || '$big' in w) return true;
    if ('$rec' in w) { const ks = Object.keys(w.$rec).sort(); return ks.length === 2 && ks[0] === 'a' && ks[1] === 'b' && isNumW(w.$rec.a) && typeof w.$rec.b === 'string'; }
  }
  return false;
}
function inSort(w: any, t: any): boolean {
  if (t === 'any') return inAny(w);
  if (t === 'str') return typeof w === 'string'; if (t === 'num') return isNumW(w); if (t === 'bool') return typeof w === 'boolean';
  if (t === 'null') return !!w && typeof w === 'object' && '$null' in w; if (t === 'absent') return !!w && typeof w === 'object' && '$absent' in w;
  if (t === 'fn') return !!w && typeof w === 'object' && ('$stub' in w || '$fn' in w); if (t === 'map') return !!w && typeof w === 'object' && '$map' in w; if (t === 'set') return !!w && typeof w === 'object' && '$set' in w;
  if (t && typeof t === 'object' && 'list' in t) return Array.isArray(w) && w.every((x: any) => (t.list === 'any' ? (typeof x === 'string' || typeof x === 'boolean' || isNumW(x) || (x && typeof x === 'object' && ('$null' in x || '$absent' in x))) : inSort(x, t.list)));
  if (t && typeof t === 'object' && 'rec' in t) return !!w && typeof w === 'object' && '$rec' in w;
  if (t && typeof t === 'object' && 'union' in t) return t.union.some((u: any) => inSort(w, u));
  return false;
}
type Meta = Record<string, any>;
function readFn(fi: FnInfo, types: PT[], fields: string[][], steers: any[][], ftypes: Record<string, any>[], f: (...a: any[]) => any, label: string, seed: number): { item: any | null; meta: Meta } {
  const L = lits(fi.src); const R = rng(seed);
  const sorts = sortsOf(types);
  const box = mkFnBox({ name: fi.name, params: [], js: '' } as any, sorts, { f: timed(f) });
  const pools = types.map((t, i) => { const base = poolOf(t, L, fields[i], R, 0, ftypes[i] ?? {}); const st = (steers[i] ?? []).flatMap((s: any) => poolOf(s, L, fields[i], R, 0, ftypes[i] ?? {})); return st.length ? [...st, ...st, ...base] : base; });
  if (!TYPED) for (let i = 0; i < pools.length; i++) pools[i] = Array.from({ length: 600 }, () => sampleSort(wideAny as any, R, R.r() < 0.5, []));
  const covCnt = new Map<string, number>(); const isAnyT = (t: any) => t === 'any' || (t && typeof t === 'object' && 'union' in t);
  const good: { in: any[]; out: any; ok: string; cov: string[] }[] = [], bad: { in: any[]; out: any }[] = []; const seen = new Set<string>(); const sig = new Map<string, number>();
  let nGood = 0, nThrow = 0, nHang = 0, nProbe = 0; const hangEx: any[] = [];
  const consider = (a: any[]) => {
    const wa = a.map(toW); if (!wa.every((w, i) => inSort(w, types[i]))) return;
    const k = JSON.stringify(wa); if (seen.has(k)) return; seen.add(k); nProbe++;
    const r = box.bb.call(a).v;
    if (r instanceof Fail) {
      if (/^HangError|hangs/.test(r.msg)) { nHang++; if (hangEx.length < 3) hangEx.push(a.map(toW)); } else { nThrow++; if (bad.length < 12) bad.push({ in: a.map(toW), out: toW(r) }); }
      return;
    }
    nGood++;
    let ow: any; try { ow = toW(r); } catch { return; }
    const os = JSON.stringify(ow); const c = sig.get(os) ?? 0; const cap = Math.max(3, Math.round(MAXGOOD * 0.45));
    const cov = a.map((v, i) => isAnyT(types[i]) ? i + ':' + tagMem(v) : '').filter(x => x); const need = cov.some(k => (covCnt.get(k) ?? 0) < 3);
    if ((c < cap || need) && good.length < 600) { sig.set(os, c + 1); for (const k of cov) covCnt.set(k, (covCnt.get(k) ?? 0) + 1); good.push({ in: a.map(toW), out: ow, ok: os, cov }); }
  };
  const n = types.length;
  // aimed: first of each pool crossed (small grid), then random
  if (TYPED && n <= 3) { const P = pools.map(p => [...new Set(p.slice(0, 6).map(x => JSON.stringify(x)))].map(x => JSON.parse(x ?? 'null'))); const grid = (i: number, cur: any[]) => { if (i === n) { consider(cur.slice()); return; } for (const v of pools[i].slice(0, n === 1 ? 14 : n === 2 ? 7 : 4)) grid(i + 1, [...cur, v]); }; grid(0, []); }
  if (TYPED) { const REP = [5, 'ab', true, null, undefined, [1, 2], ['a', 'b'], { a: 1, b: 'x' }, { $stub: { k: 'id' } }, { $map: [] }, { $set: [] }, { $big: '1' }, { $cls: 1 }, 0, '', -1, false, []];
    for (let i = 0; i < n; i++) if (isAnyT(types[i])) for (let rep = 0; rep < 2; rep++) for (const v of REP) { const a = pools.map(p => p.length ? p[R.int(p.length)] : undefined); a[i] = v; consider(a); } }
  for (let it = 0; it < NPROBE && nProbe < NPROBE; it++) {
    const a = pools.map(p => p.length ? p[R.int(p.length)] : undefined);
    if (TYPED && n >= 2 && R.r() < 0.3) { const i = R.int(n - 1), j = i + 1 + R.int(n - 1 - i); try { a[j] = JSON.parse(JSON.stringify(a[i], (_k, v) => v === undefined ? { $absentMark: 1 } : (typeof v === 'number' && !Number.isFinite(v)) ? { $numMark: String(v) } : v), (_k, v) => (v && typeof v === 'object' && '$absentMark' in v) ? undefined : (v && typeof v === 'object' && '$numMark' in v) ? Number(v.$numMark) : v); } catch { } if (R.r() < 0.4) a[j] = nudge(a[j], R); }
    if (TYPED && n >= 2 && R.r() < 0.2) {   // element-of probe: a parameter that is a member / element of another (find, includes, has ...)
      const i = R.int(n); const c = a[i]; let el: any; let have = false;
      if (Array.isArray(c) && c.length) { el = c[R.int(c.length)]; have = true; } else if (c && typeof c === 'object' && Array.isArray(c.$map) && c.$map.length) { el = c.$map[R.int(c.$map.length)][0]; have = true; } else if (c && typeof c === 'object' && Array.isArray(c.$set) && c.$set.length) { el = c.$set[R.int(c.$set.length)]; have = true; }
      if (have) { const j = (i + 1 + R.int(n - 1)) % n; if (j !== i) a[j] = el; }
    }
    consider(a);
  }
  const oT0 = outTypeW(good.map(g => g.out)); const goodIn = good.filter(g => inSort(g.out, oT0 === 'any' ? 'any' : oT0)); good.length = 0; good.push(...goodIn);
  // pick: diverse good rows, then a few throw rows
  const pick: any[] = []; const picked = new Set<any>(); const cnt2 = new Map<string, number>();
  for (const g of good) { if (pick.length >= MAXGOOD - 4) break; if (g.cov.some((k: string) => (cnt2.get(k) ?? 0) < 1)) { pick.push(g); picked.add(g); for (const k of g.cov) cnt2.set(k, (cnt2.get(k) ?? 0) + 1); } }
  const bySig = new Map<string, any[]>(); for (const g of good) { if (picked.has(g)) continue; (bySig.get(g.ok) ?? bySig.set(g.ok, []).get(g.ok)!).push(g); }
  const keys = [...bySig.keys()]; let round = 0;
  while (pick.length < MAXGOOD && keys.some(k => bySig.get(k)!.length > round)) { for (const k of keys) { const arr = bySig.get(k)!; if (arr.length > round && pick.length < MAXGOOD) pick.push(arr[round]); } round++; }
  const nBad = Math.min(bad.length, Math.max(2, Math.round(pick.length * 0.25)), MAXROWS - pick.length);
  const rows = [...pick.map(g => ({ in: g.in, out: g.out })), ...bad.slice(0, nBad)];
  const meta: Meta = { lib: fi.lib, file: fi.file, name: fi.name, public: fi.exported, params: fi.params, types: types, why: label, nProbe, nGood, nThrow, nHang, hangEx, nRows: rows.length, goodRows: pick.length, badRows: nBad, goodShare: rows.length ? +(pick.length / rows.length).toFixed(2) : 0, distinctOut: keys.length };
  if (pick.length < 4) return { item: null, meta };
  // out type from memory values (re-read wire)
  const outMem = good.map(g => g.out); const oT = oT0;
  const id = `mg1/${fi.lib}/${fi.file}::${fi.name}|f0@0`;
  const item = { id, src: 'real', set: 'held', repo: fi.lib, group: id.split('@')[0], blur: 0, kind: 'fn', scope: types.map((t, i) => ['p' + i, t]), out: oT, rows, stmts: [], file: fi.file, name: fi.name, nrows_full: rows.length, nstmts_full: 0, w: 1 };
  return { item, meta };
}
function outTypeW(ws: any[]): any {
  const tag = (v: any): string => Array.isArray(v) ? 'list' : (v && typeof v === 'object') ? ('$null' in v ? 'null' : '$absent' in v ? 'absent' : '$num' in v ? 'num' : '$rec' in v ? 'rec' : '$map' in v ? 'map' : '$set' in v ? 'set' : '$big' in v ? 'big' : ('$stub' in v || '$fn' in v) ? 'fn' : 'other') : typeof v === 'number' ? 'num' : typeof v === 'string' ? 'str' : typeof v === 'boolean' ? 'bool' : 'other';
  const tags = new Set(ws.map(tag)); if (tags.size === 1) { const t = [...tags][0]; if (t === 'list') { const et = new Set(ws.flat().map(tag)); if (et.size === 0) return { list: 'num' }; if (et.size === 1 && ['num', 'str'].includes([...et][0])) return { list: [...et][0] }; return { list: 'any' }; } if (t === 'rec') return { rec: [] }; if (t === 'other') return 'any'; return t; }
  return 'any';
}

const ts = createRequire(import.meta.url)('typescript');
function innerFn(n: any): any | null {
  const b = n.body; if (!b) return null;
  const isF = (x: any) => x && (ts.isArrowFunction(x) || ts.isFunctionExpression(x));
  if (isF(b)) return b;
  if (ts.isBlock(b)) { const last = b.statements[b.statements.length - 1]; if (last && ts.isReturnStatement(last) && isF(last.expression)) return last.expression; }
  return null;
}
const tagMem = (v: any): string => v === null ? 'null' : v === undefined ? 'absent' : typeof v === 'number' ? 'num' : typeof v === 'string' ? 'str' : typeof v === 'boolean' ? 'bool' : Array.isArray(v) ? (v.length === 0 ? 'Le' : v.every((x: any) => typeof x === 'number') ? 'Ln' : v.every((x: any) => typeof x === 'string') ? 'Ls' : 'Lx') : ('$stub' in v || '$fn' in v) ? 'fn' : '$map' in v ? 'map' : '$set' in v ? 'set' : '$big' in v ? 'big' : '$cls' in v ? 'cls' : 'rec';
function nudge(v: any, R: any): any {
  if (typeof v === 'string') return R.r() < 0.5 ? v + 'a' : v.slice(1);
  if (typeof v === 'number') return v + 1;
  if (Array.isArray(v)) return R.r() < 0.5 ? [...v, v[0] ?? 1] : v.slice(1);
  if (v && typeof v === 'object' && !('$stub' in v) && !('$map' in v) && !('$set' in v)) { const o: any = { ...v }; const ks = Object.keys(o); if (ks.length && R.r() < 0.6) o[ks[0]] = nudge(o[ks[0]], R); else o.zz = 1; return o; }
  return v;
}
function features(fi: FnInfo): Record<string, boolean> {
  const F: Record<string, boolean> = { loops: false, recursion: false, mapset: false, regex: false, callbacks: false, closure: false, strbuild: false, objects: false, throws: false, coercion: false, classes: false };
  const K = ts.SyntaxKind; const self = fi.name;
  const vis = (n: any) => {
    if ([K.ForStatement, K.ForInStatement, K.ForOfStatement, K.WhileStatement, K.DoStatement].includes(n.kind)) F.loops = true;
    if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && n.expression.text === self) F.recursion = true;
    if (ts.isNewExpression(n) && ts.isIdentifier(n.expression) && ['Map', 'Set', 'WeakMap', 'WeakSet'].includes(n.expression.text)) F.mapset = true;
    if (ts.isRegularExpressionLiteral(n)) F.regex = true;
    if (ts.isCallExpression(n) && n.arguments.some((a: any) => ts.isArrowFunction(a) || ts.isFunctionExpression(a))) F.callbacks = true;
    if (n !== fi.node && (ts.isArrowFunction(n) || ts.isFunctionExpression(n)) && ts.isReturnStatement(n.parent)) F.closure = true;
    if (ts.isTemplateExpression(n)) F.strbuild = true;
    if (ts.isBinaryExpression(n) && n.operatorToken.kind === K.PlusEqualsToken) F.strbuild = true;
    if (ts.isObjectLiteralExpression(n)) F.objects = true;
    if (ts.isThrowStatement(n)) F.throws = true;
    if (ts.isPrefixUnaryExpression(n) && n.operator === K.PlusToken) F.coercion = true;
    if (ts.isCallExpression(n) && ts.isIdentifier(n.expression) && ['Number', 'String', 'parseInt', 'parseFloat'].includes(n.expression.text)) F.coercion = true;
    if (ts.isClassDeclaration(n) || ts.isClassExpression(n)) F.classes = true;
    ts.forEachChild(n, vis);
  };
  vis(fi.node); if (innerFn(fi.node)) F.closure = true; return F;
}
// ---------- main ----------
const inv = inventory(LIB); const itemsOut = `${OUT}/items_${LIB}.jsonl`; if (existsSync(itemsOut)) unlinkSync(itemsOut);
const metas: Meta[] = []; const SRC: Record<string, string> = {};
// typing, two passes (callee types flow into callers)
const types1: Record<string, { t: any; steer: any[] }[]> = {}; const info1: Record<string, any[]> = {};
const key = (fi: FnInfo) => fi.file + '::' + fi.name;
if (TYPED) { for (const fi of inv) { const r = inferTypes(fi); types1[key(fi)] = r.map(x => ({ t: x.t, steer: x.steer })); } }
const calleeT = (fi: FnInfo) => { const o: Record<string, { t: any; steer: any[] }[]> = {}; for (const c of fi.callees) { const cf = inv.find(x => x.name === c && x.file === fi.file); if (cf) o[c] = types1[key(cf)] ?? []; } return o; };
for (const fi of inv) {
  const k = key(fi); let types: PT[]; let fields: string[][]; let why = ''; let steers: any[][] = []; let ftypes: Record<string, any>[] = [];
  if (TYPED) { const r = inferTypes(fi, calleeT(fi)); types = r.map(x => x.t); fields = r.map(x => x.fields); steers = r.map(x => x.steer); ftypes = r.map(x => x.ftypes); why = r.map((x, i) => fi.params[i] + ':' + (typeof x.t === 'string' ? x.t : JSON.stringify(x.t)) + '[' + x.why.join(' ') + ']').join('; '); }
  else { types = fi.params.map(() => 'any'); fields = fi.params.map(() => []); why = 'all any (old READ)'; }
  // objects with a known shape are generic objects ('obj') for the net; fields only steer the probes
  const mm: Meta = { features: features(fi), lib: fi.lib, file: fi.file, name: fi.name, public: fi.exported, calls: fi.callees, deps: fi.deps };
  const refusedDeps = (x: FnInfo, seen = new Set<string>()): string[] => { if (seen.has(x.name)) return []; seen.add(x.name); const o = x.deps.map(d => d.module); for (const c of x.callees) { const cf = inv.find(y => y.name === c && y.file === x.file); if (cf) o.push(...refusedDeps(cf, seen)); } return o; };
  if (!TYPED && refusedDeps(fi).length) { metas.push({ ...mm, status: 'refused-dep', why: 'old READ: calls another package / node built-in (' + [...new Set(refusedDeps(fi))].join(',') + ') directly or through a callee' }); continue; }
  let f = getFn(fi.lib, fi.file, fi.name); let fiUse = fi;
  // closure factory (returns a function): READ it CURRIED: scope = factory params + inner params; call = f(outer...)(inner...)
  if (TYPED && f) { const inn = innerFn(fi.node); if (inn) {
    const nA = fi.params.length; const f0 = f; const fi2: FnInfo = { ...fi, node: inn, params: (inn.parameters ?? []).map((p: any, i: number) => ts.isIdentifier(p.name) ? p.name.text : 'q' + i), paramNodes: inn.parameters ?? [], src: inn.getText(fi.sf) };
    if (fi2.params.length) {
      const ri = inferTypes(fi2, {}); const ro = inferTypes(fi, calleeT(fi));
      types = [...ro.map(x => x.t), ...ri.map(x => x.t)]; fields = [...ro.map(x => x.fields), ...ri.map(x => x.fields)]; steers = [...ro.map(x => x.steer), ...ri.map(x => x.steer)]; ftypes = [...ro.map(x => x.ftypes), ...ri.map(x => x.ftypes)];
      why = 'CURRIED ' + nA + '+' + fi2.params.length + ': ' + [...fi.params, ...fi2.params].map((p, i) => p + ':' + JSON.stringify(types[i])).join('; ');
      f = (...a: any[]) => { const g = f0(...a.slice(0, nA)); if (typeof g !== 'function') throw new Error('not a function'); return g(...a.slice(nA)); };
      fiUse = { ...fi, name: fi.name + '@c' + nA, params: [...fi.params, ...fi2.params], src: fi.src }; (mm as any).curried = nA;
    } } }
  if (!f) { metas.push({ ...mm, status: 'no-function', why: 'could not load the function from the module' }); continue; }
  if (fi.params.length === 0) { metas.push({ ...mm, status: 'no-params', why: 'no parameters' }); continue; }
  let r; try { r = readFn(fiUse, types, fields, steers, ftypes, f!, why, 11); } catch (e: any) { metas.push({ ...mm, status: 'read-error', why: String(e?.message ?? e).slice(0, 120) }); continue; }
  const m = { ...mm, ...r.meta, name: fiUse.name, status: r.item ? 'read' : 'poor-table' }; if (!r.item) m.why = 'fewer than 4 good rows after ' + r.meta.nProbe + ' typed probes (throws ' + r.meta.nThrow + ', hangs ' + r.meta.nHang + ')';
  if (r.item) SRC[`${fiUse.lib}|${fiUse.file}|${fiUse.name}`] = fiUse.src;
  metas.push(m); if (r.item) { (r.item as any).deps = fi.deps; (r.item as any).calls = fi.callees; appendFileSync(itemsOut, JSON.stringify(r.item) + '\n'); }
}
// dependency concepts (black boxes recorded like any function)
const depMeta: Meta[] = [];
if (TYPED) {
  const seenD = new Set<string>();
  for (const fi of inv) for (const d of fi.deps) {
    const dk = d.module + '|' + (d.member ?? ''); if (seenD.has(dk)) continue; seenD.add(dk);
    const bare = d.module.replace(/^node:/, '');
    let f: any = null, repo = '', file = '', name = '', types: PT[] = [], src = '';
    if (d.kind === 'builtin' && d.member) { try { f = req(bare)[d.member]; } catch { } repo = 'node:' + bare; name = d.member; src = ''; types = BUILTIN_T[bare + '.' + d.member] ?? ['any']; }
    else if (d.kind === 'pkg' && LIBS[d.module]) { f = getFn(d.module, LIBS[d.module][1][0], 'module.exports'); repo = d.module; file = LIBS[d.module][1][0]; name = 'module.exports'; const dinv = inventory(d.module); const di = dinv.find(x => x.name === 'module.exports') ?? dinv[0]; if (di) { types = inferTypes(di).map(x => x.t); src = di.src; } }
    if (typeof f !== 'function') { depMeta.push({ module: d.module, member: d.member, status: 'not-a-function-or-missing', kind: d.kind }); continue; }
    const fake: any = { lib: repo, file, name, src, params: types.map((_, i) => 'p' + i), exported: true, callees: [], deps: [] };
    const r = readFn(fake, types, types.map(() => []), [], [], f, 'dep', 5);
    const m = { module: d.module, member: d.member, kind: d.kind, repo, file, name, types, ...r.meta, status: r.item ? 'read' : 'poor-table' };
    depMeta.push(m); if (r.item) { r.item.id = `mg1dep/${repo}/${file}::${name}|f0@0`; r.item.group = r.item.id.split('@')[0]; appendFileSync(`${OUT}/items_${LIB}.jsonl`, JSON.stringify(r.item) + '\n'); }
  }
}
mkdirSync(`${AI}/rb1/out/src`, { recursive: true }); if (TYPED) writeFileSync(`${AI}/rb1/out/src/${LIB}.json`, JSON.stringify(SRC));
writeFileSync(`${OUT}/meta_${LIB}.json`, JSON.stringify({ lib: LIB, mode: MODE, fns: metas, deps: depMeta, missing: [...missing] }, null, 1));
const st: Record<string, number> = {}; for (const m of metas) st[m.status] = (st[m.status] ?? 0) + 1;
console.log(LIB, MODE, 'functions', metas.length, JSON.stringify(st), 'deps', depMeta.length, 'hangs', metas.reduce((s, m) => s + (m.nHang ?? 0), 0));
for (const m of metas) console.log('  ', m.name, m.status, m.status === 'read' ? `rows ${m.nRows} good ${m.goodRows} throw-rows ${m.badRows} hang ${m.nHang} out ${m.distinctOut}` : m.why ?? '');
