// ck1/ts/ckfuzz.ts: the STRONG CHECK. Differential fuzzing of a candidate program against the REAL function.
//  - inputs: table rows + aimed rows (from the whole module, made in Python) + a RICH "any" domain (Date, RegExp, class instance, null-prototype object, array with holes,
//    typed array, boxed primitive, Map, Set, function, generator, Buffer, Error, Promise, object with a toStringTag, ...)
//  - the REAL function gets the real JS value; the candidate gets the closest IMAGE in the checker language (Date -> {$date}, class instance -> record, holes -> list with absent, typed array -> opaque ...)
//  - search: coverage-guided mutation. An input is kept if the real output has a NEW signature (so the search moves into new behaviours of the real function), or if candidate and real differ (counterexample).
//  - "must change something": a candidate that is the identity / a constant on everything it was shown, while the real function differs from it, is flagged (mustChange) -- it is also a mismatch.
import { fromW, toW, Fail, sameV, rng, isTagged } from '../../data_night/reader/model/real4/r2/spec2.ts';
import { inflate, conv } from '../../data_night/reader/model/real4/r2/w2.ts';

const isCk = (v: any) => !!v && typeof v === 'object' && !Array.isArray(v) && '$ck' in v;
const mapObj = (o: any, f: (x: any) => any) => { const r: any = {}; for (const k of Object.keys(o)) r[k] = f(o[k]); return r; };
export function E(v: any): any {
  if (isCk(v)) return mapObj(v, (x: any) => (typeof x === 'string' ? x : E(x)));
  if (Array.isArray(v)) return v.map(E);
  if (v && typeof v === 'object' && !isTagged(v) && !(v instanceof Fail)) return { $rec: mapObj(v, E) };
  return toW(v);
}
export function D(w: any): any {
  if (w && typeof w === 'object' && !Array.isArray(w) && '$ck' in w) return mapObj(w, (x: any) => (typeof x === 'string' ? x : D(x)));
  if (Array.isArray(w)) return w.map(D);
  if (w && typeof w === 'object' && !isTagged(w) && '$rec' in w) return mapObj(w.$rec, D);
  return fromW(w);
}
const ck = (kind: string, p: any = {}) => ({ $ck: kind, ...p });
// ---- real value / image of a spec
class Foo { }
function* gen() { yield 1; }
export function mat(v: any): any {   // REAL JS value
  if (isCk(v)) {
    switch (v.$ck) {
      case 'date': return new Date(typeof v.t === 'number' ? v.t : NaN);
      case 're': return new RegExp(v.src, v.flags);
      case 'inst': { const o = new Foo(); Object.assign(o, mapObj(v.f, mat)); return o; }
      case 'nullp': { const o = Object.create(null); Object.assign(o, mapObj(v.f, mat)); return o; }
      case 'holes': { const a = new Array(v.n); for (const [i, x] of v.els) a[i] = mat(x); return a; }
      case 'typed': { const C: any = (globalThis as any)[v.k]; return C.from(v.vals); }
      case 'boxed': return v.p === 'str' ? new String(v.v) : v.p === 'num' ? new Number(v.v) : new Boolean(v.v);
      case 'err': return new Error(v.m);
      case 'genfn': return gen;
      case 'genobj': return gen();
      case 'buffer': return Buffer.from(v.vals);
      case 'promise': return Promise.resolve(1);
      case 'weak': return new WeakMap();
      case 'tag': { const o: any = mapObj(v.f, mat); Object.defineProperty(o, Symbol.toStringTag, { value: v.tag }); return o; }
      case 'args': return (function (..._a: any[]) { return arguments; })(...v.vals);
      case 'sym': return Symbol('s');
      case 'arrowfn': return () => 1;
      case 'asyncfn': return async () => 1;
      case 'classfn': return class A { };
    }
    throw new Error('ck kind ' + v.$ck);
  }
  if (Array.isArray(v)) return v.map(mat);
  if (v && typeof v === 'object') {
    if (isTagged(v) || v instanceof Fail) return inflate(structuredClone(v), [], 'x', { n: 0 });
    return mapObj(v, mat);
  }
  return v;
}
export function img(v: any): any {   // IMAGE in the checker language
  if (isCk(v)) {
    switch (v.$ck) {
      case 'date': return { $date: typeof v.t === 'number' ? v.t : 'NaN' };
      case 're': return { $re: v.src, flags: v.flags };
      case 'inst': case 'nullp': case 'tag': return mapObj(v.f, img);
      case 'holes': { const a: any[] = new Array(v.n).fill(undefined); for (const [i, x] of v.els) a[i] = img(x); return a; }
      case 'err': return { $err: 'Error', message: v.m };
      case 'genfn': case 'arrowfn': case 'asyncfn': return { $stub: { k: 'id' } };
      case 'classfn': return { $cls: 1 };
      default: return { $opaque: v.$ck };
    }
  }
  if (Array.isArray(v)) return v.map(img);
  if (v && typeof v === 'object' && !isTagged(v) && !(v instanceof Fail)) return mapObj(v, img);
  return v;
}
// ---- rich values
const SMALL = (R: any, S: string[], N: number[]): any => { const u = R.r(); return u < 0.3 ? R.pick(N.length ? N : [0, 1]) : u < 0.6 ? (S.length ? R.pick(S) : 'a') : u < 0.7 ? true : u < 0.8 ? null : u < 0.9 ? undefined : false; };
export function rich(R: any, S: string[], N: number[]): any {
  const k = R.int(26);
  const fields = () => { const o: any = {}; const n = R.int(3); for (let i = 0; i < n; i++) o[(S.length && R.r() < 0.6 ? R.pick(S) : R.pick(['a', 'b', 'x'])).slice(0, 12)] = SMALL(R, S, N); return o; };
  switch (k) {
    case 0: return ck('date', { t: R.pick([0, 1700000000000, -1, NaN, 8.64e15, 1e3, R.pick(N.length ? N : [5])]) });
    case 1: return ck('re', { src: R.pick(['a', '^x$', '[a-z]+', '\\d', '(?:)', R.pick(S.length ? S.map(s => s.replace(/[\\^$.*+?()[\]{}|\/]/g, '\\$&')) : ['q'])]), flags: R.pick(['', 'g', 'i', 'gi', 'm', 'u', 's', 'y']) });
    case 2: case 3: return ck('inst', { f: fields() });
    case 4: case 5: return ck('nullp', { f: fields() });
    case 6: { const n = R.int(5); return ck('holes', { n, els: Array.from({ length: n }, (_, i) => i).filter(() => R.r() < 0.5).map(i => [i, SMALL(R, S, N)]) }); }
    case 7: return ck('typed', { k: R.pick(['Uint8Array', 'Int8Array', 'Uint16Array', 'Float32Array', 'Float64Array', 'Int32Array']), vals: Array.from({ length: R.int(4) }, () => R.int(200)) });
    case 8: return ck('boxed', { p: 'str', v: R.pick(S.length ? S : ['a']) });
    case 9: return ck('boxed', { p: 'num', v: R.pick([0, 1, 5, NaN]) });
    case 10: return ck('boxed', { p: 'bool', v: R.r() < 0.5 });
    case 11: return ck('err', { m: 'e' });
    case 12: return ck('genfn'); case 13: return ck('genobj'); case 14: return ck('buffer', { vals: Array.from({ length: R.int(4) }, () => R.int(256)) });
    case 15: return ck('promise'); case 16: return ck('weak'); case 17: return ck('tag', { tag: R.pick(['Map', 'Set', 'Date', 'RegExp', 'Array', 'Foo', 'Object', 'String', 'Number', 'Arguments', 'Generator', 'Error']), f: fields() });
    case 18: return ck('args', { vals: Array.from({ length: R.int(3) }, () => SMALL(R, S, N)) });
    case 19: return ck('arrowfn'); case 20: return ck('asyncfn'); case 21: return ck('classfn');
    case 22: return { $map: Array.from({ length: R.int(3) }, () => [toW(R.pick([1, 'a', 'b'])), toW(R.pick([1, 2, 'x']))]) };
    case 23: return { $set: Array.from({ length: R.int(3) }, () => toW(R.pick([1, 'a', 2]))) };
    case 24: return { $stub: R.pick([{ k: 'id' }, { k: 'const', v: true }, { k: 'const', v: false }, { k: 'throw' }]) };
    default: return { $big: String(R.pick([0, 1, -1, 12345678901234])) };
  }
}
// ---- mutation
const WS = ['\n', '\r', '\t', ' ', ' ', '\r\n', ' ', '\v', '\f', '﻿', '​'];
function mutStr(s: string, R: any, S: string[]): string {
  const t = R.r() < 0.25 ? R.pick(WS) : R.pick(S.length ? S : ['a']); const k = R.int(11); const p = R.int(s.length + 1);
  if (k === 0) return s.slice(0, p) + t + s.slice(p); if (k === 1) return t + s; if (k === 2) return s + t;
  if (k === 3 && s.length) { const q = R.int(s.length); return s.slice(0, q) + t.slice(0, 1) + s.slice(q + 1); }
  if (k === 4 && s.length) { const q = R.int(s.length); return s.slice(0, q) + s.slice(q + 1); }
  if (k === 5) return s + s; if (k === 6 && s.length) { const q = R.int(s.length); const c = s[q]; return s.slice(0, q) + (c === c.toUpperCase() ? c.toLowerCase() : c.toUpperCase()) + s.slice(q + 1); }
  if (k === 7) return t; if (k === 8) return t + s + t; if (k === 9 && s.length) return s.slice(0, R.int(s.length)); if (k === 10 && s.length) { const q = R.int(s.length); return s.slice(0, q) + t + s.slice(q + 1); }
  return s + t;
}
function mutNum(x: number, R: any, N: number[]): number {
  const k = R.int(10); const c = N.length && R.r() < 0.6 ? R.pick(N) : R.pick([0, 1, -1, 2, 10, 0.5, 255, 1000, 1e16, NaN, Infinity, -0]);
  if (k === 0) return x + 1; if (k === 1) return x - 1; if (k === 2) return x * 2; if (k === 3) return -x; if (k === 4) return c; if (k === 5) return c + 1; if (k === 6) return c - 1; if (k === 7) return x / 2; if (k === 8) return Math.floor(x) + 0.5; return c;
}
function mutAny(v: any, R: any, S: string[], N: number[], richOK: boolean, depth = 0): any {
  if (R.r() < 0.1) { if (richOK && R.r() < 0.6) return rich(R, S, N); return R.pick([0, 1, -1, 'a', '', true, false, null, undefined, [], {}, NaN, ...N.slice(0, 3), ...S.slice(0, 3)]); }
  if (isCk(v)) { if (v.f && R.r() < 0.5) { const f = { ...v.f }; const ks = Object.keys(f); if (ks.length && R.r() < 0.5) delete f[R.pick(ks)]; else f[(S.length ? R.pick(S) : 'a').slice(0, 12)] = SMALL(R, S, N); return { ...v, f }; } return rich(R, S, N); }
  if (typeof v === 'string') return mutStr(v, R, S);
  if (typeof v === 'number') return mutNum(v, R, N);
  if (typeof v === 'boolean') return !v;
  if (Array.isArray(v)) { const k = R.int(4); const c = [...v]; if (k === 0 || !c.length) c.push(c.length && R.r() < 0.5 ? c[R.int(c.length)] : SMALL(R, S, N)); else if (k === 1) c.pop(); else if (k === 2) { const i = R.int(c.length); c[i] = depth < 2 ? mutAny(c[i], R, S, N, richOK, depth + 1) : c[i]; } else c.push(...c); return c; }
  if (v !== null && v !== undefined && typeof v === 'object') {
    if (isTagged(v) || v instanceof Fail) return R.r() < 0.5 ? v : rich(R, S, N);
    const o: any = { ...v }; const ks = Object.keys(o); const k = R.int(4);
    if (k === 0 || !ks.length) o[(S.length && R.r() < 0.7 ? R.pick(S) : R.pick(['a', 'b', 'id', 'name', 'type', 'x'])).slice(0, 14)] = SMALL(R, S, N);
    else if (k === 1) delete o[R.pick(ks)]; else { const q = R.pick(ks); o[q] = depth < 2 ? mutAny(o[q], R, S, N, richOK, depth + 1) : o[q]; } return o;
  }
  return SMALL(R, S, N);   // null / absent
}
const OUTSIDE = new Set(['boxed', 'tag', 'typed', 'buffer', 'genobj', 'promise', 'weak', 'args', 'genfn', 'asyncfn', 'sym']);   // values whose IMAGE in the checker language loses what the real function can see
const hasOut = (v: any): boolean => isCk(v) ? (OUTSIDE.has(v.$ck) || (v.f ? Object.values(v.f).some(hasOut) : false)) : Array.isArray(v) ? v.some(hasOut) : (v && typeof v === 'object' && !isTagged(v) && !(v instanceof Fail)) ? Object.values(v).some(hasOut) : false;
const sig = (r: any): string => {
  if (r instanceof Fail) return 'F';
  const t = typeof r; if (r === null || r === undefined || t === 'boolean') return String(r);
  if (t === 'number') return 'n:' + (Number.isNaN(r) ? 'NaN' : r === 0 ? (Object.is(r, -0) ? '-0' : '0') : !Number.isFinite(r) ? 'inf' : Number.isInteger(r) ? 'int' + Math.min(Math.abs(r), 3) : 'f');
  if (t === 'string') return 's:' + r.length.toString().slice(0, 2) + ':' + r.slice(0, 4);
  if (Array.isArray(r)) return 'a:' + Math.min(r.length, 4) + ':' + (r.length ? sig(r[0]) : '');
  try { return 'o:' + Object.keys(r).slice(0, 4).join(',') + ':' + JSON.stringify(r).slice(0, 12); } catch { return 'o'; }
};
export type FuzzDeps = { run: (c: any, env: any, names: string[]) => any; asFail: (o: any, w: any) => any; call: (args: any[]) => any; mkEnv: (names: string[], a: any[]) => any };
export function ckfuzz(q: any, d: FuzzDeps): any {
  const R = rng(q.seed ?? 5); const S: string[] = q.strs ?? []; const N: number[] = q.nums ?? []; const names: string[] = q.names; const cand = q.cand;
  const anyIdx = new Set<number>(q.anyIdx ?? []); const failmode = !!q.failmode; const budget = q.budget ?? 6000; const maxBad = q.maxBad ?? 6;
  const seedRows: any[][] = [...(q.rows ?? []), ...(q.aimed ?? [])].map((r: any[]) => r.map(D));
  const st = { n: 0, skipFail: 0, bad: 0, badIn: 0, badOut: 0, richN: 0, candIdent: true, candConst: true, firstCandOut: undefined as any, haveFirst: false, realSigs: new Set<string>(), realDistinct: new Set<string>(), candDistinct: new Set<string>(), realConstWithCand: true };
  const bads: any[] = []; const pool: any[][] = []; const seen = new Set<string>(); const sigsKept = new Set<string>();
  function test(spec: any[]): boolean {   // returns true if kept as interesting
    const key = JSON.stringify(spec.map(E)); if (seen.has(key)) return false; seen.add(key);
    let real: any;
    try { real = d.call(spec.map(mat)); } catch { real = new Fail('x'); }
    const isRich = spec.some(x => isCk(x)); if (isRich) st.richN++;
    if (real instanceof Fail && !failmode) { st.skipFail++; return false; }
    const a = spec.map(img);
    const out = d.asFail(d.run(cand, d.mkEnv(names, a), names), real); const ex = !!(out && out.__err);
    st.n++;
    const ok = !ex && sameV(out, real);
    const rk = JSON.stringify(E(real)); st.realDistinct.add(rk.slice(0, 200)); if (!ex) st.candDistinct.add(JSON.stringify(E(out)).slice(0, 200));
    if (!ex) { if (!st.haveFirst) { st.firstCandOut = out; st.haveFirst = true; } else if (!sameV(out, st.firstCandOut)) st.candConst = false; if (!a.some((x: any) => sameV(out, x))) st.candIdent = false; } else { st.candConst = false; st.candIdent = false; }
    if (!ok) { st.bad++; const outside = spec.some(hasOut); if (outside) st.badOut++; else st.badIn++; if (bads.length < maxBad) bads.push({ in: spec.map(E), real: toW(real), cand: ex ? 'ERR' : toW(out), rich: isRich, outside }); return true; }
    const sg = sig(real) + '|' + spec.map(x => (isCk(x) ? x.$ck : typeof x)).join(',');
    if (!sigsKept.has(sg)) { sigsKept.add(sg); st.realSigs.add(sig(real)); return true; }
    return false;
  }
  for (const r of seedRows) { if (st.bad >= maxBad) break; if (test(r) && pool.length < 600) pool.push(r); }
  if (!pool.length) for (const r of seedRows.slice(0, 20)) pool.push(r);
  // phase A: each "any" parameter x each rich kind (the whole zoo, systematically)
  if (anyIdx.size && seedRows.length) {
    for (let rep = 0; rep < 4 && st.bad < maxBad; rep++) for (const i of anyIdx) for (let kk = 0; kk < 60 && st.bad < maxBad; kk++) {
      const base = [...seedRows[R.int(Math.min(seedRows.length, 12))]]; base[i] = rich(R, S, N); if (test(base) && pool.length < 600) pool.push(base);
    }
  }
  // phase B: coverage-guided differential mutation
  for (let it = 0; it < budget && st.bad < maxBad && pool.length; it++) {
    const base = pool[R.int(pool.length)]; const a = [...base]; const np = 1 + (R.r() < 0.3 ? 1 : 0);
    for (let m = 0; m < np; m++) { const i = R.int(a.length || 1); if (a.length) a[i] = mutAny(a[i], R, S, N, anyIdx.has(i)); }
    if (test(a)) { if (pool.length < 600) pool.push(a); else pool[R.int(600)] = a; }
  }
  const mustChange = st.bad > 0 && (st.candConst || st.candIdent);
  return { status: 'ok', n: st.n, skipFail: st.skipFail, bad: st.bad, badIn: st.badIn, badOut: st.badOut, bads, richN: st.richN, realDistinct: st.realDistinct.size, candDistinct: st.candDistinct.size, candConst: st.candConst, candIdent: st.candIdent, mustChange, nsig: sigsKept.size };
}
export function ckrun(q: any, d: FuzzDeps): any {   // evaluate given specs on real and candidate
  const names: string[] = q.names;
  return { status: 'ok', outs: q.rows.map((r: any[]) => { const spec = r.map(D); let real: any; try { real = d.call(spec.map(mat)); } catch { real = new Fail('x'); } const o = d.asFail(d.run(q.cand, d.mkEnv(names, spec.map(img)), names), real); return { real: toW(real), cand: o && o.__err ? 'ERR' : toW(o), same: !(o && o.__err) && sameV(o, real) }; }) };
}
