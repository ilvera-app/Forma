// w2srv.ts (W2 = W1 + generic objects (obj), failure as an output class (throw), mutation inputs (mutate))
// w1srv.ts (W1): persistent server. W1 evaluator (M17 sum ideas + opaque sorts + runtime primitives) on spec2 values.
// cmds: check (cands vs table rows), exact (cands vs the REAL function; aimed inputs; failures of the real function are skipped and counted),
//       cols, eval (cand on rows -> outputs), sample (random inputs of sort keys), truth.
import { createInterface } from 'node:readline';
import { readFileSync, existsSync } from 'node:fs';
import { samples, fromW, toW, Fail, sameV, sampleSort, rng, isTagged } from '../../data_night/reader/model/real4/r2/spec2.ts';
import { mkFnBox } from '../../data_night/reader/model/real4/r2/fnbox.ts';
// @ts-ignore
import { byName } from './prims.mjs';

export const tagOf = (v: any): string => v instanceof Fail ? 'fail' : v === null ? 'null' : v === undefined ? 'absent' : typeof v === 'number' ? 'num' : typeof v === 'string' ? 'str' : typeof v === 'boolean' ? 'bool' : Array.isArray(v) ? 'list'
  : ('$stub' in v || '$fn' in v) ? 'fn' : '$cls' in v ? 'cls' : '$map' in v ? 'map' : '$set' in v ? 'set' : '$big' in v ? 'big' : isTagged(v) ? 'other' : 'rec';
function splitTop(s: string, sep: string): string[] { const out: string[] = []; let d = 0, cur = ''; for (const ch of s) { if (ch === '<' || ch === '{') d++; if (ch === '>' || ch === '}') d--; if (ch === sep && d === 0) { out.push(cur); cur = ''; } else cur += ch; } out.push(cur); return out; }
const mkCache = new Map<string, (v: any) => boolean>();
export function matcher(k: string): (v: any) => boolean {
  let m = mkCache.get(k); if (m) return m;
  if (k === 'num') m = v => typeof v === 'number'; else if (k === 'str') m = v => typeof v === 'string'; else if (k === 'bool') m = v => typeof v === 'boolean';
  else if (k === 'null') m = v => v === null; else if (k === 'absent') m = v => v === undefined;
  else if (['fn', 'cls', 'map', 'set', 'big'].includes(k)) m = v => tagOf(v) === k;
  else if (k === 'obj') m = v => tagOf(v) === 'rec';
  else if (k.startsWith('L<')) { const e = matcher(k.slice(2, -1)); m = v => Array.isArray(v) && v.every(e); }
  else if (k.startsWith('U<')) { const ms = splitTop(k.slice(2, -1), '|').map(matcher); m = v => ms.some(f => f(v)); }
  else if (k.startsWith('R{')) { const fs = splitTop(k.slice(2, -1), ',').map(x => { const i = x.indexOf(':'); return [x.slice(0, i), matcher(x.slice(i + 1))] as [string, (v: any) => boolean]; }); m = v => tagOf(v) === 'rec' && Object.keys(v).length === fs.length && fs.every(([f, mm]) => f in v && mm(v[f])); }
  else m = () => false;
  mkCache.set(k, m); return m;
}
const toInt = (x: number) => Number.isNaN(x) ? 0 : !Number.isFinite(x) ? x : Math.trunc(x) + 0;
function sliceA(s: string, i: number, j: number): string { const n = s.length; let a = toInt(i), b = toInt(j); a = a < 0 ? Math.max(n + a, 0) : Math.min(a, n); b = b < 0 ? Math.max(n + b, 0) : Math.min(b, n); let r = ''; for (let k = a; k < b; k++) r += String.fromCharCode(s.charCodeAt(k)); return r; }
function indexA(s: string, t: string): number { for (let i = 0; i + t.length <= s.length; i++) { let ok = true; for (let k = 0; k < t.length; k++) if (s.charCodeAt(i + k) !== t.charCodeAt(k)) { ok = false; break; } if (ok) return i; } return -1; }
function strLt(a: string, b: string): boolean { const n = Math.min(a.length, b.length); for (let i = 0; i < n; i++) { const x = a.charCodeAt(i), y = b.charCodeAt(i); if (x !== y) return x < y; } return a.length < b.length; }
class FailErr extends Error {}
const ITERCAP = 20000, SELFCAP = 20000, SELFDEPTH = 60; let SELFD = 0, SELFCALLS = 0, ITER = 0;
const evt = (x: any, en: any) => { if (++ITER > ITERCAP) throw new Error('loopcap'); return evalW(x, en); };
const keyW = (k: any) => JSON.stringify(toW(k === 0 ? 0 : k));
const DEFS: Record<string, { names: string[]; expr: any[] }> = {}; let CALLDEPTH = 0;
const hasOwn = (o: any, k: any) => o !== null && o !== undefined && typeof o === 'object' && Object.prototype.hasOwnProperty.call(o, k);
const isInt = (x: number) => Number.isFinite(x) && Math.floor(x) === x;
export function evalW(e: any[], env: any): any {
  const ev = (x: any[], en = env) => evalW(x, en);
  switch (e[0]) {
    case 'lit': return fromW(e[1]);
    case 'nullv': return null; case 'absv': return undefined;
    case 'up': return ev(e[1]);
    case 'typeis': return tagOf(ev(e[2])) === e[1];
    case 'case': { const v = ev(e[1]); for (const [mk, nm, b] of e[2] as [string, string, any[]][]) if (matcher(mk)(v)) return ev(b, { ...env, [nm]: v }); throw new Error('case: no member'); }
    case 'prim': { const p = byName[e[1]]; const a = e.slice(2).map((x: any[]) => ev(x)); return p.call(...a); }
    case 'var': return env[e[1]];
    case 'let': return ev(e[3], { ...env, [e[1]]: ev(e[2]) });
    case 'add': return ev(e[1]) + ev(e[2]); case 'sub': return ev(e[1]) - ev(e[2]); case 'mul': return ev(e[1]) * ev(e[2]);
    case 'div': return ev(e[1]) / ev(e[2]); case 'mod': return ev(e[1]) % ev(e[2]);
    case 'neg': return -ev(e[1]); case 'floor': return Math.floor(ev(e[1]));
    case 'lt': case 'le': { const a = ev(e[1]), b = ev(e[2]); if (typeof a === 'string') { const l = strLt(a, b); return e[0] === 'lt' ? l : l || a === b; } return e[0] === 'lt' ? a < b : a <= b; }
    case 'eq': { const a = ev(e[1]), b = ev(e[2]); if (typeof a === 'number') return !Number.isNaN(a) && (a === b); return a === b; }
    case 'not': return !ev(e[1]);
    case 'and': { const a = ev(e[1]), b = ev(e[2]); return a ? b : false; }
    case 'or': { const a = ev(e[1]), b = ev(e[2]); return a ? true : b; }
    case 'if': return ev(e[1]) ? ev(e[2]) : ev(e[3]);
    case 'cat': { const r = ev(e[1]) + ev(e[2]); if (r.length > 100000) throw new Error('strcap'); return r; }
    case 'slen': return ev(e[1]).length;
    case 'slice': return sliceA(ev(e[1]), ev(e[2]), ev(e[3]));
    case 'sindex': return indexA(ev(e[1]), ev(e[2]));
    case 'sat': { const s = ev(e[1]), p = toInt(ev(e[2])); return p < 0 || p >= s.length ? '' : String.fromCharCode(s.charCodeAt(p)); }
    case 'list': { const r: any[] = []; for (let i = 2; i < e.length; i++) r.push(ev(e[i])); return r; }
    case 'llen': return ev(e[1]).length;
    case 'lget': { const l = ev(e[1]), i = ev(e[2]), d = ev(e[3]); return isInt(i) && i >= 0 && i < l.length ? l[i] : d; }
    case 'lcat': { const r = [...ev(e[1]), ...ev(e[2])]; if (r.length > 100000) throw new Error('listcap'); return r; }
    case 'map': return ev(e[1]).map((x: any) => ev(e[3], { ...env, [e[2]]: x }));
    case 'filter': return ev(e[1]).filter((x: any) => ev(e[3], { ...env, [e[2]]: x }));
    case 'fold': { const l = ev(e[1]); let acc = ev(e[2]); for (const x of l) acc = ev(e[5], { ...env, [e[3]]: acc, [e[4]]: x }); return acc; }
    case 'rec': { const o: any = {}; for (const [f, x] of e[1] as [string, any[]][]) o[f] = ev(x); return o; }
    case 'get': return ev(e[1])[e[2]];
    case 'throw': throw new FailErr('throw');
    case 'oget': { const o = ev(e[1]), k = ev(e[2]); return hasOwn(o, k) ? o[k] : undefined; }
    case 'ohas': return hasOwn(ev(e[1]), ev(e[2]));
    case 'okeys': return Object.keys(ev(e[1]));
    case 'olen': return Object.keys(ev(e[1])).length;
    case 'foldc': { const s = ev(e[1]); let acc = ev(e[2]); for (let i = 0; i < s.length; i++) acc = evt(e[5], { ...env, [e[3]]: acc, [e[4]]: s[i] }); return acc; }
    case 'foldn': { const n = ev(e[1]); let acc = ev(e[2]); for (let i = 0; i < n; i++) { acc = evt(e[5], { ...env, [e[3]]: acc, [e[4]]: i }); } return acc; }
    case 'some': { for (const x of ev(e[1])) if (evt(e[3], { ...env, [e[2]]: x })) return true; return false; }
    case 'every': { for (const x of ev(e[1])) if (!evt(e[3], { ...env, [e[2]]: x })) return false; return true; }
    case 'findi': { const l = ev(e[1]); for (let i = 0; i < l.length; i++) if (evt(e[3], { ...env, [e[2]]: l[i] })) return i; return -1; }
    case 'find': { const l = ev(e[1]); for (const x of l) if (evt(e[3], { ...env, [e[2]]: x })) return x; return ev(e[4]); }
    case 'somec': { const s = ev(e[1]); for (let i = 0; i < s.length; i++) if (evt(e[3], { ...env, [e[2]]: s[i] })) return true; return false; }
    case 'everyc': { const s = ev(e[1]); for (let i = 0; i < s.length; i++) if (!evt(e[3], { ...env, [e[2]]: s[i] })) return false; return true; }
    case 'findic': { const s = ev(e[1]); for (let i = 0; i < s.length; i++) if (evt(e[3], { ...env, [e[2]]: s[i] })) return i; return -1; }
    case 'somen': { const n = ev(e[1]); for (let i = 0; i < n; i++) { if (evt(e[3], { ...env, [e[2]]: i })) return true; } return false; }
    case 'everyn': { const n = ev(e[1]); for (let i = 0; i < n; i++) { if (!evt(e[3], { ...env, [e[2]]: i })) return false; } return true; }
    case 'findin': { const n = ev(e[1]); for (let i = 0; i < n; i++) { if (evt(e[3], { ...env, [e[2]]: i })) return i; } return -1; }
    case 'tonum': return Number(ev(e[1]));
    case 'tostr': return String(ev(e[1]));
    case 'mnew': return { $map: [] }; case 'snew': return { $set: [] };
    case 'mget': { const m = ev(e[1]), k = ev(e[2]); const kk = keyW(k); for (const [a, b] of m.$map) if (JSON.stringify(a) === kk) return fromW(b); return undefined; }
    case 'mhas': { const m = ev(e[1]), k = ev(e[2]); const kk = keyW(k); return m.$map.some(([a]: any[]) => JSON.stringify(a) === kk); }
    case 'mset': { const m = ev(e[1]), k = ev(e[2]), v = ev(e[3]); const kk = keyW(k); const out: any[] = []; let hit = false; for (const [a, b] of m.$map) { if (JSON.stringify(a) === kk) { out.push([a, toW(v)]); hit = true; } else out.push([a, b]); } if (!hit) out.push([toW(k === 0 ? 0 : k), toW(v)]); return { $map: out }; }
    case 'msize': return ev(e[1]).$map.length;
    case 'mkeys': return ev(e[1]).$map.map(([a]: any[]) => fromW(a));
    case 'shas': { const m = ev(e[1]), k = ev(e[2]); const kk = keyW(k); return m.$set.some((a: any) => JSON.stringify(a) === kk); }
    case 'sadd': { const m = ev(e[1]), k = ev(e[2]); const kk = keyW(k); if (m.$set.some((a: any) => JSON.stringify(a) === kk)) return m; return { $set: [...m.$set, toW(k === 0 ? 0 : k)] }; }
    case 'ssize': return ev(e[1]).$set.length;
    case 'svals': return ev(e[1]).$set.map((a: any) => fromW(a));
    case 'self': { const top = env.__top, names: string[] = env.__names; if (!top) throw new Error('noself'); if (e.length - 1 !== names.length) throw new Error('selfarity'); const env2: any = { __top: top, __names: names }; names.forEach((nm: string, i: number) => env2[nm] = ev(e[1 + i])); if (++SELFCALLS > SELFCAP) throw new Error('selfcap'); if (++SELFD > SELFDEPTH) { SELFD--; throw new Error('selfdeep'); } try { return evalW(top, env2); } finally { SELFD--; } }
    case 'call': { const d = DEFS[e[1]]; if (!d) throw new Error('no def ' + e[1]); const env2: any = {}; d.names.forEach((nm: string, i: number) => env2[nm] = ev(e[2 + i])); if (++CALLDEPTH > 50) { CALLDEPTH = 0; throw new Error('deep'); } try { return evalW(d.expr, env2); } finally { CALLDEPTH = Math.max(0, CALLDEPTH - 1); } }
  }
  throw new Error('op ' + e[0]);
}
function run(e: any, env: any, names?: string[]): any { try { SELFD = 0; SELFCALLS = 0; ITER = 0; if (names) { env.__top = e; env.__names = names; } return evalW(e, env); } catch (x) { return x instanceof FailErr ? new Fail('throw') : { __err: 1 }; } }
const asFail = (o: any, want: any) => (o && o.__err && want instanceof Fail) ? new Fail('err') : o;
// ---- random values of sort keys (for synthetic items)
export function sampleKey(k: string, R: any, edge: boolean, extra: number[], strs: string[]): any {
  if (k === 'num' || k === 'bool' || k === 'null' || k === 'absent' || ['fn', 'cls', 'map', 'set', 'big'].includes(k)) return sampleSort(k as any, R, edge, extra);
  if (k === 'str') { if (strs.length && R.r() < 0.35) { const s = R.pick(strs); const u = R.r(); return u < 0.5 ? s : u < 0.75 ? 'a' + s + 'b' : s + s; } return sampleSort('str', R, edge); }
  if (k === 'obj') { const o: any = {}; const n = R.r() < 0.2 ? 0 : 1 + R.int(3); const ks = [...strs.filter(s => s), 'a', 'b', 'id', 'name', 'x', 'type']; for (let i = 0; i < n; i++) o[R.pick(ks)] = sampleKey(R.pick(['num', 'str', 'bool', 'null']), R, edge, extra, strs); return o; }
  if (k.startsWith('L<')) { const e = k.slice(2, -1); const n = R.r() < 0.2 ? 0 : 1 + R.int(5); const a: any[] = []; for (let i = 0; i < n; i++) a.push(sampleKey(e, R, edge, extra, strs)); return a; }
  if (k.startsWith('U<')) return sampleKey(R.pick(splitTop(k.slice(2, -1), '|')), R, edge, extra, strs);
  if (k.startsWith('R{')) { const o: any = {}; for (const x of splitTop(k.slice(2, -1), ',')) { const i = x.indexOf(':'); o[x.slice(0, i)] = sampleKey(x.slice(i + 1), R, edge, extra, strs); } return o; }
  throw new Error('key ' + k);
}
// ---- real function boxes (MG1: loaded by mg1/ts/lib.ts: dependencies followed, every call under a time limit)
import { createRequire } from 'node:module';
import { ckfuzz, ckrun } from './ckfuzz.ts';
import { conv } from '../../data_night/reader/model/real4/r2/w2.ts';
import { getFn, timed } from './lib.ts';
const req = createRequire(import.meta.url);
const boxes = new Map<string, any>();
function box(j: any) {
  const k = j.repo + '|' + j.file + '|' + j.name; if (boxes.has(k)) return boxes.get(k);
  let b: any = null;
  try {
    let name: string = j.name; let cur = 0; const m = /@c(\d+)$/.exec(name); if (m) { cur = Number(m[1]); name = name.replace(/@c\d+$/, ''); }
    let f: any = j.repo.startsWith('node:') ? req(j.repo.slice(5))[name] : getFn(j.repo, j.file, name);
    if (typeof f === 'function') {
      if (cur) { const f0 = f; f = (...a: any[]) => { const g = f0(...a.slice(0, cur)); if (typeof g !== 'function') throw new Error('not a function'); return g(...a.slice(cur)); }; }
      b = mkFnBox({ name, params: [], js: '' } as any, j.sorts, { tame: false, f: timed(f) });
    }
  } catch { b = null; }
  boxes.set(k, b); return b;
}
const mkEnv = (names: string[], a: any[]) => { const env: any = {}; names.forEach((nm, i) => env[nm] = a[i]); return env; };

// ---- mutation inputs: perturb table inputs toward values that change the REAL function's output
const SPECIAL = ['\x1b[31m', '\x1b[0m', '&amp;', '&lt;', '&#39;', '%20', '\\n', '0x1F', 'ff', 'FF', 'Ab9', ' ', '\t', '\n', '"', "'", '-', '_', '.', '/', '\\', '\u{1F600}', 'é', '  ', 'true', 'null', '1e3', '-1', 'a-b', 'A', 'z', '[', ']', '{', '}', '*', '?', '^', '$', '|'];
function mutStr(s: string, R: any, S: string[]): string {
  const pool = S.length && R.r() < 0.6 ? S : SPECIAL; const t = R.pick(pool.length ? pool : SPECIAL); const k = R.int(9); const p = R.int(s.length + 1);
  if (k === 0) return s.slice(0, p) + t + s.slice(p);
  if (k === 1) return t + s; if (k === 2) return s + t;
  if (k === 3 && s.length) { const q = R.int(s.length); return s.slice(0, q) + t.slice(0, 1) + s.slice(q + 1); }
  if (k === 4 && s.length) { const q = R.int(s.length); return s.slice(0, q) + s.slice(q + 1); }
  if (k === 5) return s + s; if (k === 6 && s.length) { const q = R.int(s.length); const c = s[q]; return s.slice(0, q) + (c === c.toUpperCase() ? c.toLowerCase() : c.toUpperCase()) + s.slice(q + 1); }
  if (k === 7) return t; if (k === 8) return ' ' + s + ' ';
  return s + t;
}
function mutNum(x: number, R: any, N: number[]): number {
  const k = R.int(9); const c = N.length && R.r() < 0.5 ? R.pick(N) : R.pick([0, 1, -1, 2, 10, 0.5, 255, 1000, 1e16, NaN, Infinity]);
  if (k === 0) return x + 1; if (k === 1) return x - 1; if (k === 2) return x * 2; if (k === 3) return -x; if (k === 4) return c; if (k === 5) return c + 1; if (k === 6) return c - 1; if (k === 7) return x / 2; return Math.floor(x) + 0.5;
}
function mutAny(v: any, R: any, S: string[], N: number[], depth = 0): any {
  const sw = R.r() < 0.12; if (sw) return R.pick([0, 1, -1, 'a', '', true, false, null, undefined, [], {}, 'xxx', NaN, ...N.slice(0, 3), ...S.slice(0, 3)]);
  if (typeof v === 'string') return mutStr(v, R, S);
  if (typeof v === 'number') return mutNum(v, R, N);
  if (typeof v === 'boolean') return !v;
  if (Array.isArray(v)) { const k = R.int(4); const c = [...v]; if (k === 0 || !c.length) c.push(c.length ? c[R.int(c.length)] : R.pick([0, 'a', ...S.slice(0, 2), ...N.slice(0, 2)])); else if (k === 1) c.pop(); else if (k === 2) { const i = R.int(c.length); c[i] = depth < 2 ? mutAny(c[i], R, S, N, depth + 1) : c[i]; } else c.push(...c); return c; }
  if (v !== null && v !== undefined && typeof v === 'object') {
    if (isTagged(v) || v instanceof Fail) return v;
    const o: any = { ...v }; const ks = Object.keys(o); const k = R.int(4);
    if (k === 0 || !ks.length) o[S.length && R.r() < 0.6 ? R.pick(S) : R.pick(['a', 'b', 'id', 'name', 'type', 'x'])] = R.pick([0, 1, 'a', true, null, undefined, [], {}]);
    else if (k === 1) delete o[R.pick(ks)]; else { const q = R.pick(ks); o[q] = depth < 2 ? mutAny(o[q], R, S, N, depth + 1) : o[q]; } return o;
  }
  return v;   // null / absent stay
}
function doMutate(q: any): any {
  const bx = box(q); if (!bx) return { id: q.id, status: 'no-rec' };
  const R = rng(q.seed ?? 7); const S: string[] = q.strs ?? []; const N: number[] = q.nums ?? [];
  const base: any[][] = (q.rows as any[][]).slice(0, q.nbase ?? 10).map(r => r.map(fromW));
  if (!base.length) return { id: q.id, status: 'no-rows' };
  const call = (a: any[]) => { try { return bx.bb.call(a).v; } catch { return new Fail('x'); } };
  const bout = base.map(a => call(a));
  const keepIn: any[] = [], keepCh: any[] = [], keepFail: any[] = []; const seenIn = new Set<string>(); const nsig = new Map<string, number>();
  const budget = q.budget ?? 3000; const capIn = q.capIn ?? 60, capCh = q.capCh ?? 80;
  for (let it = 0; it < budget && (keepIn.length < capIn || keepCh.length < capCh); it++) {
    const bi = R.int(base.length); const a = base[bi].map((v: any) => v); const np = 1 + (R.r() < 0.3 ? 1 : 0);
    if (!a.length) break;
    for (let m = 0; m < np; m++) { const i = R.int(a.length); a[i] = mutAny(a[i], R, S, N); }
    const wi = JSON.stringify(a.map(toW)); if (seenIn.has(wi)) continue; seenIn.add(wi);
    const r = call(a); const rw = JSON.stringify(toW(r));
    const changed = !sameV(r, bout[bi]); const sameAsIn = a.some((v: any) => sameV(r, v));
    const isFail = r instanceof Fail;
    if (isFail !== (bout[bi] instanceof Fail)) { if (keepFail.length < 30) keepFail.push({ in: a.map(toW), out: toW(r), why: 'failflip' }); continue; }
    if (isFail) continue;
    const c = nsig.get(rw) ?? 0;
    if (!sameAsIn && c < 3 && keepIn.length < capIn) { nsig.set(rw, c + 1); keepIn.push({ in: a.map(toW), out: toW(r), why: 'notin' }); }
    else if (changed && c < 2 && keepCh.length < capCh) { nsig.set(rw, c + 1); keepCh.push({ in: a.map(toW), out: toW(r), why: 'changed' }); }
  }
  const nIdent = bout.filter((o: any, i: number) => base[i].some((v: any) => sameV(o, v))).length;
  return { id: q.id, status: 'ok', rows: [...keepIn, ...keepCh, ...keepFail], nIn: keepIn.length, nCh: keepCh.length, nFail: keepFail.length, baseIdent: nIdent, nbase: base.length };
}
const rl = createInterface({ input: process.stdin });
rl.on('line', (line: string) => {
  let q: any; try { q = JSON.parse(line); } catch (e: any) { process.stdout.write(JSON.stringify({ status: 'badjson' }) + '\n'); return; }
  let out: any;
  try {
    if (q.cmd === 'check') {
      const names = q.names; const rows = q.rows.map((r: any) => ({ env: mkEnv(names, r.in.map(fromW)), out: fromW(r.out) }));
      const res = q.cands.map((c: any) => { const bad: number[] = []; for (let i = 0; i < rows.length; i++) { const o = asFail(run(c, rows[i].env, names), rows[i].out); if (o && o.__err || !sameV(o, rows[i].out)) { bad.push(i); if (bad.length >= (q.count ? 6 : 1)) break; } } return { ok: bad.length === 0, bad }; });
      out = { id: q.id, res };
    } else if (q.cmd === 'exact') {
      const bx = box(q); if (!bx) out = { id: q.id, status: 'no-rec' };
      else {
        const seeds: number[] = q.seeds ?? [880011]; let inputs = seeds.flatMap((sd: number) => samples(q.sorts, sd, q.n ?? 250, q.consts ?? []));
        if (q.inputs) inputs = inputs.concat(q.inputs.map((r: any[]) => r.map(fromW)));
        const names = q.names; let nfail = 0; const truth: any[] = [];
        for (const a of inputs) { let r: any; try { r = bx.bb.call(a).v; } catch { r = new Fail('x'); } truth.push(r); if (r instanceof Fail) nfail++; }
        const res = q.cands.map((c: any) => {
          let bad = 0, n = 0, firstBad: any = null; const bads: any[] = [];
          for (let k = 0; k < inputs.length; k++) {
            const a = inputs[k], r = truth[k]; if (r instanceof Fail && !q.failmode) continue;
            const x = asFail(run(c, mkEnv(names, a), names), r); const ex = !!(x && x.__err); n++;
            if (ex || !sameV(x, r)) { bad++; if (!firstBad) firstBad = { in: a.map(toW), want: toW(r), got: ex ? 'ERR' : toW(x) }; if (bads.length < 5) bads.push({ in: a.map(toW), out: toW(r) }); if (bad > 5) break; }
          }
          return { bad, n, firstBad, bads, nfail, ntot: inputs.length };
        });
        out = { id: q.id, status: 'ok', res };
      }
    } else if (q.cmd === 'ckfuzz' || q.cmd === 'ckrun') {   // CK1: strong check (rich domain + module-aimed rows + differential fuzzing)
      const bx = box(q); if (!bx) out = { id: q.id, status: 'no-rec' };
      else {
        const deps = { run, asFail, mkEnv, call: (args: any[]) => { try { return conv(bx.f(...args)); } catch (e: any) { return new Fail(String(e?.name ?? 'Error') + ': ' + String(e?.message ?? e).slice(0, 50)); } } };
        out = { id: q.id, ...(q.cmd === 'ckfuzz' ? ckfuzz(q, deps) : ckrun(q, deps)) };
      }
    } else if (q.cmd === 'cols') {
      const names = q.names; const rows = q.rows.map((r: any) => mkEnv(names, r.in.map(fromW)));
      out = { id: q.id, cols: q.cands.map((c: any) => rows.map((env: any) => { const o = run(c, env, names); return (o && o.__err) ? null : o; })) };
    } else if (q.cmd === 'eval') {   // cand on input rows -> outputs (wire) or null
      const names = q.names; out = { id: q.id, outs: q.rows.map((r: any) => { const o = run(q.cand, mkEnv(names, r.map(fromW)), names); return (o && o.__err) ? null : { v: toW(o) }; }) };
    } else if (q.cmd === 'sample') {   // random input rows for sort keys
      const R = rng(q.seed ?? 1); const keys: string[] = q.keys; const rows: any[] = [];
      for (let i = 0; i < q.n; i++) rows.push(keys.map(k => toW(sampleKey(k, R, R.r() < 0.5, q.extra ?? [], q.strs ?? []))));
      out = { id: q.id, rows };
    } else if (q.cmd === 'replay') {   // real function on given wire inputs -> wire outputs (null for failure)
      const bx = box(q); if (!bx) out = { id: q.id, status: 'no-rec' }; else out = { id: q.id, status: 'ok', outs: q.rows.map((r: any[]) => { try { const v = bx.bb.call(r.map(fromW)).v; return v instanceof Fail ? { fail: 1, hang: /^HangError/.test(v.msg) ? 1 : 0 } : { v: toW(v) }; } catch { return { fail: 2 }; } }) };
    } else if (q.cmd === 'defs') { for (const [k, v] of Object.entries(q.defs)) DEFS[k] = v as any; out = { id: q.id, status: 'ok', n: Object.keys(DEFS).length };
    } else if (q.cmd === 'mutate') { out = doMutate(q);
    } else if (q.cmd === 'truth') {
      const bx = box(q); if (!bx) out = { id: q.id, status: 'no-rec' }; else { const inputs = (q.seeds ?? [880099]).flatMap((sd: number) => samples(q.sorts, sd, q.n ?? 40, q.consts ?? [])); out = { id: q.id, status: 'ok', rows: inputs.map((a: any) => { const r = bx.bb.call(a).v; return r instanceof Fail ? null : { in: a.map(toW), out: toW(r) }; }).filter((x: any) => x) }; }
    } else out = { id: q.id, status: 'bad-cmd' };
  } catch (e: any) { out = { id: q.id, status: 'error', why: String(e?.message ?? e).slice(0, 200) }; }
  process.stdout.write(JSON.stringify(out) + '\n');
});
