// long1: a "repo" of N core-set functions that call each other (call form), inlining, reference evaluation, edits.
// A function = { id, params, ret, body } ; body is a core expression where ['call', j, arg1, ...] calls function j (index j).
// Inlining turns a call into lets: let p0 = a0 in let p1 = a1 in <body of j inlined>. Parameter names are unique per function
// (f<id>_<k>) so lets never capture.
import { gen, genProg, typeOf, size, rng, randArgs, randVal, runA, compileB, same, ser, litOf, SIGS, RETS, LN, LS, LR, REC, teq, tkey, usesVar } from '../core1/core.ts';
import type { T, V, E, Prog, R } from '../core1/core.ts';

export type Fn = { id: number; params: [string, T][]; ret: T; body: E; level: number };
export type Repo = Fn[];

// size with calls (call = 1 + args)
export function csize(e: E): number {
  if (!Array.isArray(e)) return 0;
  if (e[0] === 'call') return 1 + e.slice(2).reduce((s: number, x: E) => s + csize(x), 0);
  if (e[0] === 'lit' || e[0] === 'var') return 1;
  if (e[0] === 'list') return 1 + e.slice(2).reduce((s: number, x: E) => s + csize(x), 0);
  if (e[0] === 'rec') return 1 + (e[1] as [string, E][]).reduce((s, [, x]) => s + csize(x), 0);
  if (e[0] === 'get') return 1 + csize(e[1]);
  if (e[0] === 'let') return 1 + csize(e[2]) + csize(e[3]);
  if (e[0] === 'map' || e[0] === 'filter') return 1 + csize(e[1]) + csize(e[3]);
  if (e[0] === 'fold') return 1 + csize(e[1]) + csize(e[2]) + csize(e[5]);
  return 1 + e.slice(1).reduce((s: number, x: E) => s + csize(x), 0);
}
export const OWNMAX = Number(process.env.OWNMAX ?? 6);
let OWN = OWNMAX;
export const callsOf = (e: E, out: Set<number> = new Set()): Set<number> => {
  if (!Array.isArray(e)) return out;
  if (e[0] === 'call') out.add(e[1]);
  if (e[0] === 'lit') return out;
  if (e[0] === 'rec') { for (const [, x] of e[1] as [string, E][]) callsOf(x, out); return out; }
  for (const x of e) if (Array.isArray(x)) callsOf(x, out);
  return out;
};

// inline all calls (callee bodies taken from `repo`)
export function inl(repo: Repo, e: E, memo?: Map<number, E>): E {
  if (!Array.isArray(e)) return e;
  if (e[0] === 'lit' || e[0] === 'var') return e;
  if (e[0] === 'call') {
    const f = repo[e[1]]; const args = e.slice(2).map((a: E) => inl(repo, a, memo));
    let body = inlBody(repo, f, memo);
    for (let k = f.params.length - 1; k >= 0; k--) body = ['let', f.params[k][0], args[k], body];
    return body;
  }
  if (e[0] === 'rec') return ['rec', (e[1] as [string, E][]).map(([f, x]) => [f, inl(repo, x, memo)])];
  return e.map((x: any) => Array.isArray(x) ? inl(repo, x, memo) : x);
}
export function inlBody(repo: Repo, f: Fn, memo?: Map<number, E>): E {
  if (memo) { const h = memo.get(f.id); if (h) return h; }
  const r = inl(repo, f.body, memo); if (memo) memo.set(f.id, r); return r;
}
export const progOf = (repo: Repo, f: Fn, memo?: Map<number, E>): Prog => ({ params: f.params, ret: f.ret, body: inlBody(repo, f, memo) });

// ---------- zero value (to test that a call matters) ----------
const zeroOf = (t: T): E => t === 'num' ? litOf(0) : t === 'str' ? litOf('') : t === 'bool' ? ['lit', false] : (typeof t === 'object' && 'list' in t) ? ['list', t.list] : ['rec', (t as any).rec.map(([f, u]: [string, T]) => [f, zeroOf(u)])];
const replaceCalls = (e: E, t: (e: E) => E): E => {
  if (!Array.isArray(e)) return e; if (e[0] === 'lit' || e[0] === 'var') return e;
  if (e[0] === 'call') return t(e);
  if (e[0] === 'rec') return ['rec', (e[1] as [string, E][]).map(([f, x]) => [f, replaceCalls(x, t)])];
  return e.map((x: any) => Array.isArray(x) ? replaceCalls(x, t) : x);
};

const anyVar = (e: E): boolean => Array.isArray(e) && (e[0] === 'var' || (e[0] !== 'lit' && (e[0] === 'rec' ? (e[1] as any[]).some(p => anyVar(p[1])) : e.some(x => Array.isArray(x) && anyVar(x)))));

// ---------- wrappers: an expression of type t_call -> an expression of type `want` (or any type if want undefined) ----------
function wrap(R: R, call: E, tc: T, want: T | undefined, ctx: [string, T][]): [E, T] | null {
  const g = (t: T, n: number) => gen(t, n, ctx, R, 1);
  const opts: [T, () => E][] = [];
  const same_ = (): [T, () => E] => [tc, () => R.r() < 0.5 ? ['if', g('bool', 1 + R.int(3)), call, g(tc, 1 + R.int(3))] : ['if', g('bool', 1 + R.int(3)), g(tc, 1 + R.int(3)), call]];
  opts.push(same_());
  if (tc === 'num') {
    for (const k of ['add', 'sub', 'mul', 'div', 'mod']) opts.push(['num', () => R.r() < 0.5 ? [k, call, g('num', 1 + R.int(2))] : [k, g('num', 1 + R.int(2)), call]]);
    for (const k of ['lt', 'le', 'eq']) opts.push(['bool', () => [k, call, g('num', 1 + R.int(2))]]);
    opts.push(['num', () => ['neg', call]], ['num', () => ['floor', call]]);
  } else if (tc === 'str') {
    opts.push(['str', () => R.r() < 0.5 ? ['cat', call, g('str', 1 + R.int(2))] : ['cat', g('str', 1 + R.int(2)), call]], ['num', () => ['slen', call]], ['bool', () => ['eq', call, g('str', 1)]], ['bool', () => ['lt', call, g('str', 1)]], ['str', () => ['sat', call, g('num', 1)]]);
  } else if (tc === 'bool') {
    opts.push(['bool', () => ['not', call]], ['bool', () => ['and', call, g('bool', 1 + R.int(3))]], ['bool', () => ['or', call, g('bool', 1 + R.int(3))]]);
    for (const t of ['num', 'str'] as T[]) opts.push([t, () => ['if', call, g(t, 1 + R.int(3)), g(t, 1 + R.int(3))]]);
  } else if (typeof tc === 'object' && 'list' in tc) {
    opts.push(['num', () => ['llen', call]], [tc, () => ['lcat', call, g(tc, 1 + R.int(2))]]);
  } else if (typeof tc === 'object' && 'rec' in tc) {
    opts.push(['num', () => ['get', call, 'a']], ['str', () => ['get', call, 'b']]);
  }
  const ok = want === undefined ? opts : opts.filter(([t]) => teq(t, want));
  if (!ok.length) return null;
  const [t, mk] = R.pick(ok); return [mk(), t];
}

const renameSig = (id: number, sig: [string, T][]): [string, T][] => sig.map(([, t], k) => ['f' + id + '_' + k, t]);
const INL_MAX = 500;

// generate function `id` at `level`. callees = chosen callee functions (may be empty). wantRet fixes the return type (edits).
export function genFn(R: R, repo: Repo, id: number, level: number, callees: Fn[], wantRet?: T, sig?: [string, T][]): Fn | null {
  const params = sig ?? renameSig(id, R.pick(SIGS));
  for (let attempt = 0; attempt < 60; attempt++) {
    let body: E; let ret: T;
    if (!callees.length) {
      ret = wantRet ?? R.pick(RETS); body = gen(ret, 3 + R.int(5), params, R);
    } else {
      const mkCall = (c: Fn): E => ['call', c.id, ...c.params.map(([, t]) => gen(t, 1 + R.int(2), params, R, 1))];
      const c1 = callees[0]; const call1 = mkCall(c1);
      if (!anyVar(call1)) continue;
      const w = wrap(R, call1, c1.ret, callees.length === 1 ? wantRet : undefined, params);
      if (!w) continue;
      let [e1, t1] = w;
      if (callees.length >= 2) {
        const c2 = callees[1]; const call2 = mkCall(c2);
        if (!anyVar(call2)) continue;
        if (teq(c2.ret, t1)) { e1 = ['if', gen('bool', 1 + R.int(3), params, R, 1), e1, call2]; }
        else { const w2 = wrap(R, call2, c2.ret, t1, params); if (!w2) continue; e1 = R.r() < 0.5 ? ['if', gen('bool', 1 + R.int(3), params, R, 1), e1, w2[0]] : ['if', gen('bool', 1 + R.int(3), params, R, 1), w2[0], e1]; }
        if (wantRet && !teq(t1, wantRet)) continue;
      }
      body = e1; ret = t1; if (wantRet && !teq(ret, wantRet)) continue;
    }
    try { typeOf(inl([...repo, { id, params, ret, body, level }] as Repo, body), Object.fromEntries(params)); } catch { continue; }
    const f: Fn = { id, params, ret, body, level };
    if (!okFn(R, repo, f, callees.length > 0)) continue;
    return f;
  }
  return null;
}
// the function must depend on a parameter, vary, have a small inlined size, and every call must matter
export function okFn(R: R, repo: Repo, f: Fn, hasCalls: boolean): boolean {
  if (!f.params.some(([n]) => usesVar(f.body, n))) return false;
  const full = [...repo]; full[f.id] = f;
  if (csize(f.body) > OWN) return false;
  const ib = inl(full, f.body); if (size(ib) > INL_MAX) return false;
  const pr: Prog = { params: f.params, ret: f.ret, body: ib };
  const g = compileB(pr); const R2 = rng(f.id * 31 + 7); const outs = new Set<string>(); let big = false;
  const ins: V[][] = []; for (let i = 0; i < 120; i++) ins.push(randArgs(pr, R2));
  const o1: V[] = [];
  for (const a of ins) { let o: V; try { o = g(...a); } catch { return false; } const k = ser(o); if (k.length > 3000) big = true; outs.add(k); o1.push(o); }
  if (outs.size < 2 || big) return false;
  if (hasCalls) {   // each call must change the output when the call result is replaced by the zero value
    const calls: E[] = []; const collect = (e: E) => { if (!Array.isArray(e)) return; if (e[0] === 'call') { calls.push(e); return; } if (e[0] === 'lit') return; if (e[0] === 'rec') { (e[1] as any[]).forEach(([, x]) => collect(x)); return; } e.forEach((x: any) => collect(x)); };
    collect(f.body);
    for (const c of calls) {
      const body2 = replaceCalls(f.body, e => e === c ? zeroOf(full[e[1]].ret) : e);
      const g2 = compileB({ params: f.params, ret: f.ret, body: inl(full, body2) }); let diff = 0;
      for (let i = 0; i < ins.length; i++) { let o: V; try { o = g2(...ins[i]); } catch { continue; } if (!same(o, o1[i])) diff++; }
      if (diff < 6) return false;
    }
  }
  return true;
}

// ---------- repo generator ----------
export function genRepo(N: number, seed: number): { repo: Repo; D: number } {
  const R = rng(seed * 1000003 + N);
  const D = Math.min(12, N); const repo: Repo = [];
  for (let i = 0; i < N; i++) {
    const level = Math.floor(i * D / N);
    let f: Fn | null = null;
    for (let tries = 0; tries < 40 && !f; tries++) {
      let callees: Fn[] = [];
      if (level > 0 && R.r() < (process.env.DEEP ? 1.01 : 0.95)) {
        const pickLow = (): Fn | null => {
          const lv = R.r() < (process.env.DEEP ? 0.97 : 0.7) ? [level - 1] : Array.from({ length: level }, (_, x) => x);
          const cand = repo.filter(g => lv.includes(g.level)); return cand.length ? R.pick(cand) : null;
        };
        const a = pickLow(); if (a) callees.push(a);
        if (a && R.r() < 0.25) { const b = pickLow(); if (b && b.id !== a.id) callees.push(b); }
        if (!callees.length) { const any = repo.filter(g => g.level < level); if (any.length) callees.push(R.pick(any)); }
      }
      f = genFn(R, repo, i, level, callees);
    }
    if (!f) throw new Error('gen failed at ' + i);
    repo.push(f);
  }
  return { repo, D };
}

// ---------- graph ----------
export function depthOf(repo: Repo): number[] { const d: number[] = []; for (const f of repo) { let m = 0; for (const c of callsOf(f.body)) m = Math.max(m, d[c] + 1); d.push(m); } return d; }
// transitive callers of k (functions whose behaviour depends on k), using the given call sets
export function dependents(calls: Set<number>[], k: number): number[] {
  const out: number[] = []; const seen = new Set<number>([k]);
  for (let i = k + 1; i < calls.length; i++) { for (const c of calls[i]) if (seen.has(c)) { seen.add(i); out.push(i); break; } }
  return out;   // indices ascending = bottom-up order
}

// ---------- edits ----------
function mutate(R: R, e: E): E | null {
  // collect mutation sites outside lambdas
  const sites: { path: number[]; kind: string }[] = [];
  const walk = (x: E, path: number[], inLam: boolean) => {
    if (!Array.isArray(x)) return;
    const k = x[0];
    if (k === 'lit') { if (typeof x[1] === 'number') sites.push({ path, kind: 'num' }); else if (typeof x[1] === 'string' && !inLam) sites.push({ path, kind: 'str' }); return; }
    if (k === 'var') return;
    if (k === 'rec') return;
    if (['lt', 'le', 'add', 'sub', 'and', 'or', 'mul', 'div', 'if'].includes(k)) sites.push({ path, kind: k });
    const lam = k === 'map' || k === 'filter' || k === 'fold';
    x.forEach((c: any, i: number) => { if (i > 0 && Array.isArray(c)) walk(c, [...path, i], inLam || (lam && i >= 3)); });
  };
  walk(e, [], false);
  if (!sites.length) return null;
  const s = R.pick(sites);
  const clone = (x: any): any => Array.isArray(x) ? x.map(clone) : x;
  const out = clone(e); let cur = out; for (const i of s.path.slice(0, -1)) cur = cur[i];
  const node = s.path.length ? cur[s.path[s.path.length - 1]] : out;
  const rep = (n: any) => { if (s.path.length) cur[s.path[s.path.length - 1]] = n; else return n; return out; };
  if (s.kind === 'num') { const v = typeof node[1] === 'number' ? node[1] : 0; const nv = R.pick([0, 1, 2, 3, -1, 10, 0.5]); if (nv === v) return null; node[1] = nv; return out; }
  if (s.kind === 'str') { node[1] = R.pick(['', 'a', ' ', '-', node[1] + 'a']); return out; }
  const swap: Record<string, string> = { lt: 'le', le: 'lt', add: 'sub', sub: 'add', and: 'or', or: 'and', mul: 'add', div: 'mul' };
  if (s.kind === 'if') { const t = node[2]; node[2] = node[3]; node[3] = t; return out; }
  node[0] = swap[s.kind]; return out;
}
export function makeEdit(R: R, repo: Repo, k: number, kind: 'M' | 'A'): Fn | null {
  OWN = kind === 'A' ? Math.min(OWNMAX, 5) : OWNMAX;
  try { return makeEdit0(R, repo, k, kind); } finally { OWN = OWNMAX; }
}
function makeEdit0(R: R, repo: Repo, k: number, kind: 'M' | 'A'): Fn | null {
  const f = repo[k];
  for (let attempt = 0; attempt < 80; attempt++) {
    let nf: Fn | null = null;
    if (kind === 'M') {
      const b = mutate(R, f.body); if (!b) continue;
      try { typeOf(inl(repo, b), Object.fromEntries(f.params)); } catch { continue; }
      nf = { ...f, body: b };
    } else {
      // regenerate: same signature, same return type; callees among lower functions of lower level
      const lower = repo.filter(g => g.id < k && g.level < f.level);
      const callees: Fn[] = []; if (lower.length && R.r() < 0.85) { callees.push(R.pick(lower)); if (R.r() < 0.2) callees.push(R.pick(lower)); }
      const c2 = callees.length === 2 && callees[0].id === callees[1].id ? [callees[0]] : callees;
      nf = genFn(R, repo.slice(0, k), k, f.level, c2, f.ret, f.params);
      if (nf) nf = { ...nf, id: k };
    }
    if (!nf) continue;
    const full = [...repo]; full[k] = nf;
    if (!okFn(R, full, nf, callsOf(nf.body).size > 0)) continue;
    if (size(inl(full, nf.body)) > INL_MAX) continue;
    // must really change the behaviour of f (on random + edge inputs)
    const ga = compileB(progOf(repo, f)), gb = compileB(progOf(full, nf)); const R2 = rng(k * 77 + attempt); let diff = 0;
    const pr = progOf(repo, f);
    for (let i = 0; i < 300; i++) { const a = randArgs(pr, R2); if (!same(ga(...a), gb(...a))) diff++; }
    if (diff < 3) continue;
    return nf;
  }
  return null;
}

// text of an expression in call form (calls shown as f<id>(args))
import { show } from '../core1/core.ts';
export function cshow(e: E): string {
  const conv = (x: E): E => {
    if (!Array.isArray(x)) return x; if (x[0] === 'lit' || x[0] === 'var') return x;
    if (x[0] === 'call') return ['var', 'f' + x[1] + '(' + x.slice(2).map((a: E) => cshow(a)).join(', ') + ')'];
    if (x[0] === 'rec') return ['rec', (x[1] as [string, E][]).map(([f, y]) => [f, conv(y)])];
    return x.map((y: any) => Array.isArray(y) ? conv(y) : y);
  };
  return show(conv(e));
}
