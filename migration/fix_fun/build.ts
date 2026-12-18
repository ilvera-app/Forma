// The builder: sees ONLY rows (inputs, stub specs, result, ordered call trace). Never the hidden body.
// Method: bottom-up enumeration of F-expressions, deduplicated by BEHAVIOUR (values + call trace over all contexts); loop bodies are enumerated
// in element contexts (one context per list element), then loops are assembled and fed to the top enumeration. Every hit is checked on ALL rows.
import { evalF, evSer, ser, mkStub, interpOf, obsKey, isFn, same, sameObs } from './ff.ts';
import type { E, V, Ev, PT, FnT, Row, Obs, Ty } from './ff.ts';
export const tyOf = (t: PT): Ty => typeof t === 'string' ? t : 'list' in t ? 'L' + ({ num: 'N', str: 'S', bool: 'B' } as any)[t.list] : 'fn';
type Ctx = { r: number; extra: { [n: string]: V } };
type Cand = { e: E; ty: Ty; sz: number };
export type Done = { row: Row; obs: Obs };
const POOL_NUM = [0, 1, 2, 3, -1, 10, 0.5, 100], POOL_STR = ['', ' ', 'a', '-', ':'];
const elemTy = (t: Ty) => t === 'LN' ? 'num' : t === 'LS' ? 'str' : 'bool';
const listOf = (t: Ty) => t === 'num' ? 'LN' : t === 'str' ? 'LS' : 'LB';
const usesVar = (e: any, n: string): boolean => Array.isArray(e) ? (e[0] === 'var' ? e[1] === n : e[0] === 'lit' ? false : e.some(x => usesVar(x, n))) : false;
const sizeOf = (e: E): number => e[0] === 'lit' || e[0] === 'var' ? 1 : e[0] === 'lam' ? 1 + sizeOf(e[2]) : 1 + e.slice(1).reduce((s: number, x: any) => s + (Array.isArray(x) ? (typeof x[0] === 'string' ? sizeOf(x) : 0) : 0), 0);

type EnumOpts = { vars: [string, Ty][]; fns: [string, FnT][]; ctxs: Ctx[]; mk: (c: Ctx, tr: Ev[]) => any; smax: number; cap: number; deadline: number; nums: number[]; strs: string[];
  seeds?: Map<number, { e: E; ty: Ty }[]>; target?: { ty: Ty; key: string; accept: (e: E) => boolean } };
function enumerate(o: EnumOpts): { hit: E | null; cands: Cand[]; n: number } {
  const seen = new Set<string>(); const all: Cand[] = []; const by: Map<string, Cand[]>[] = []; let n = 0; let hit: E | null = null;
  const keyOf = (e: E): string | null => {
    const parts: string[] = [];
    for (const c of o.ctxs) { const tr: Ev[] = []; let v: V; try { v = evalF(e, o.mk(c, tr)); } catch { return null; } if (typeof v === 'function') return null; parts.push(ser(v) + '#' + evSer(tr)); }
    return parts.join('|');
  };
  const add = (sz: number, e: E, ty: Ty) => {
    n++; const k = keyOf(e); if (k === null) return; const sk = ty + '|' + k; if (seen.has(sk)) return; seen.add(sk);
    const c = { e, ty, sz }; all.push(c); const m = by[sz] ?? (by[sz] = new Map()); const a = m.get(ty); if (a) a.push(c); else m.set(ty, [c]);
    if (o.target && !hit && ty === o.target.ty && k === o.target.key && o.target.accept(e)) hit = e;
  };
  const get = (sz: number, ty: Ty): Cand[] => by[sz]?.get(ty) ?? [];
  const go = () => n > o.cap || Date.now() > o.deadline || hit !== null;
  const NUMT = ['num'], CMPT = ['num', 'str'], EQT = ['num', 'str', 'bool'];
  for (let s = 1; s <= o.smax && !go(); s++) {
    if (s === 1) {
      for (const [v, t] of o.vars) add(1, ['var', v], t);
      for (const x of o.nums) add(1, ['lit', Number.isNaN(x) ? { $num: 'NaN' } : x], 'num');
      for (const x of o.strs) add(1, ['lit', x], 'str');
      add(1, ['lit', true], 'bool'); add(1, ['lit', false], 'bool');
      for (const [f, ft] of o.fns) if (ft.fn.length === 0) add(1, ['call', ['var', f]], ft.ret);
    } else {
      for (const sd of o.seeds?.get(s) ?? []) add(s, sd.e, sd.ty);
      for (const t of ['num']) for (const c of get(s - 1, 'num')) { add(s, ['neg', c.e], 'num'); }
      for (const c of get(s - 1, 'bool')) add(s, ['not', c.e], 'bool');
      for (const c of get(s - 1, 'str')) add(s, ['slen', c.e], 'num');
      for (const t of ['LN', 'LS', 'LB']) for (const c of get(s - 1, t)) add(s, ['llen', c.e], 'num');
      for (let i = 1; i <= s - 2 && !go(); i++) {
        const j = s - 1 - i;
        for (const a of get(i, 'num')) for (const b of get(j, 'num')) { if (go()) break; for (const op of ['add', 'sub', 'mul', 'div']) add(s, [op, a.e, b.e], 'num'); }
        for (const t of CMPT) for (const a of get(i, t)) for (const b of get(j, t)) { if (go()) break; add(s, ['lt', a.e, b.e], 'bool'); add(s, ['le', a.e, b.e], 'bool'); }
        for (const t of EQT) for (const a of get(i, t)) for (const b of get(j, t)) { if (go()) break; add(s, ['eq', a.e, b.e], 'bool'); }
        for (const a of get(i, 'bool')) for (const b of get(j, 'bool')) { if (go()) break; add(s, ['and', a.e, b.e], 'bool'); add(s, ['or', a.e, b.e], 'bool'); }
        for (const a of get(i, 'str')) for (const b of get(j, 'str')) { if (go()) break; add(s, ['cat', a.e, b.e], 'str'); }
        for (const a of get(i, 'LN')) for (const b of get(j, 'num')) { if (go()) break; add(s, ['lget', a.e, b.e, ['lit', 0]], 'num'); }
        // call with 1 argument
      }
      for (const [f, ft] of o.fns) {
        if (ft.fn.length === 1) for (const a of get(s - 1, ft.fn[0])) add(s, ['call', ['var', f], a.e], ft.ret);
        if (ft.fn.length === 2) for (let i = 1; i <= s - 2 && !go(); i++) for (const a of get(i, ft.fn[0])) for (const b of get(s - 1 - i, ft.fn[1])) { if (go()) break; add(s, ['call', ['var', f], a.e, b.e], ft.ret); }
      }
      // if / lget-with-default: sizes i + j + k = s-1
      for (let i = 1; i <= s - 3 && !go(); i++) for (let j = 1; i + j <= s - 2; j++) {
        const k = s - 1 - i - j;
        for (const c of get(i, 'bool')) for (const t of ['num', 'str', 'bool']) for (const a of get(j, t)) for (const b of get(k, t)) { if (go()) break; add(s, ['if', c.e, a.e, b.e], t); }
      }
      // seq(call, X): the value of the call is dropped (only its trace stays)
      for (let a = 1; a <= s - 2 && !go(); a++) for (const c of by[a] ? [...by[a].values()].flat() : []) {
        if (c.e[0] !== 'call') continue;
        for (const t of ['num', 'str', 'bool', 'LN', 'LS']) for (const b of get(s - 1 - a, t)) { if (go()) break; add(s, ['seq', c.e, b.e], t); }
      }
    }
  }
  return { hit, cands: all, n };
}

export type BOpts = { smaxBody: number; smaxTop: number; cap: number; deadline: number };
export function build(params: [string, PT][], ret: PT, done: Done[], o: BOpts): { prog: E | null; why: string } {
  const rows = done.map(d => d.row);
  const nonFn = params.filter(([, t]) => !isFn(t)).map(([n, t]) => [n, tyOf(t)] as [string, Ty]);
  const fns = params.filter(([, t]) => isFn(t)).map(([n, t]) => [n, t as FnT] as [string, FnT]);
  const mk = (c: Ctx, tr: Ev[]) => { const env: any = {}; params.forEach(([n, t], i) => env[n] = isFn(t) ? mkStub(n, rows[c.r].inp[i], t, tr) : rows[c.r].inp[i]); Object.assign(env, c.extra); return env; };
  // constants found in the WISH: arguments of calls that are constant in all rows; common prefixes/suffixes of string arguments
  const nums = new Set<number>(POOL_NUM), strs = new Set<string>(POOL_STR);
  const cols = new Map<string, V[]>();
  for (const d of done) for (const ev of d.obs.ev) if (ev[0] !== '#') ev[1].forEach((a, ai) => { const g = ev[0] + ':' + ai; (cols.get(g) ?? cols.set(g, []).get(g)!).push(a); });
  for (const vs of cols.values()) {
    if (vs.every(x => typeof x === 'number') && new Set(vs.map(ser)).size === 1) nums.add(vs[0]);
    if (vs.every(x => typeof x === 'string')) {
      if (new Set(vs).size === 1) strs.add(vs[0]);
      let p = vs[0]; for (const s of vs) { let k = 0; while (k < p.length && k < s.length && p[k] === s[k]) k++; p = p.slice(0, k); } if (p) strs.add(p);
      let q = vs[0]; for (const s of vs) { let k = 0; while (k < q.length && k < s.length && q[q.length - 1 - k] === s[s.length - 1 - k]) k++; q = q.slice(q.length - k); } if (q) strs.add(q);
    }
  }
  const numL = [...nums], strL = [...strs];
  const retFn = isFn(ret);
  const rt = retFn ? (ret as FnT).ret : tyOf(ret);
  // ---- top contexts and targets
  let topCtx: Ctx[] = [], targetKey = '';
  let lamParams: [string, string][] = [];
  if (!retFn) { topCtx = rows.map((_, r) => ({ r, extra: {} })); targetKey = done.map(d => obsKey(d.obs)).join('|'); }
  else {
    lamParams = (ret as FnT).fn.map((t, i) => ['y' + i, t] as [string, string]);
    const parts: string[] = [];
    done.forEach((d, r) => { if ((d.row.probes ?? []).length !== 1) return; const k = d.obs.ev.findIndex(e => e[0] === '#'); if (k !== 0) return;   // events before the probe (cb called while creating) are not supported
      const ex: any = {}; lamParams.forEach(([n], i) => ex[n] = d.row.probes![0][i]); topCtx.push({ r, extra: ex }); parts.push(ser(d.obs.res[0]) + '#' + evSer(d.obs.ev.slice(1))); });
    targetKey = parts.join('|');
    if (topCtx.length < 4) return { prog: null, why: 'closure created calls a callback (not supported) or too few probe rows' };
  }
  const vars: [string, Ty][] = [...nonFn, ...lamParams as [string, Ty][]];
  // ---- loop bodies (element contexts)
  const seeds = new Map<number, { e: E; ty: Ty }[]>();
  const addSeed = (sz: number, e: E, ty: Ty) => { (seeds.get(sz) ?? seeds.set(sz, []).get(sz)!).push({ e, ty }); };
  const deadline = o.deadline;
  for (const [ln, lt] of vars) {
    if (!lt.startsWith('L')) continue;
    const et = elemTy(lt);
    const elCtx: Ctx[] = []; for (const c of topCtx) { const L = mk(c, [])[ln] as V[]; if (!Array.isArray(L)) continue; L.slice(0, 4).forEach(x => elCtx.push({ r: c.r, extra: { ...c.extra, x } })); }
    if (elCtx.length < 3) continue;
    const bodiesE = enumerate({ vars: [...vars, ['x', et]], fns, ctxs: elCtx, mk, smax: o.smaxBody, cap: 30000, deadline: Math.min(deadline, Date.now() + 3000), nums: numL, strs: strL }).cands.filter(c => usesVar(c.e, 'x'));
    const L = ['var', ln];
    const initLeaves = (ty: Ty): E[] => [...(ty === 'num' ? numL.map(x => ['lit', x]) : ty === 'str' ? strL.map(x => ['lit', x]) : [['lit', true], ['lit', false]]), ...vars.filter(v => v[1] === ty).map(v => ['var', v[0]])];
    for (const b of bodiesE) {
      if (b.ty === 'bool') {
        addSeed(2 + b.sz, ['filter', L, 'x', b.e], lt); addSeed(2 + b.sz, ['any', L, 'x', b.e], 'bool'); addSeed(2 + b.sz, ['all', L, 'x', b.e], 'bool');
        for (const d of initLeaves(et)) addSeed(3 + b.sz, ['find', L, 'x', b.e, d], et);
      }
      if (b.ty === 'num' || b.ty === 'str' || b.ty === 'bool') addSeed(2 + b.sz, ['map', L, 'x', b.e], listOf(b.ty));
    }
    // fold: acc contexts (two random-ish accumulators of the result type)
    for (const at of new Set([rt, 'num'])) {
      if (at !== 'num' && at !== 'str' && at !== 'bool') continue;
      const accV: V[] = at === 'num' ? [0, 3, -1] : at === 'str' ? ['', 'a'] : [true, false];
      const fCtx: Ctx[] = []; for (const c of elCtx) for (const a of accV) fCtx.push({ r: c.r, extra: { ...c.extra, a } });
      const bodiesF = enumerate({ vars: [...vars, ['x', et], ['a', at]], fns, ctxs: fCtx, mk, smax: o.smaxBody, cap: 30000, deadline: Math.min(deadline, Date.now() + 3000), nums: numL, strs: strL }).cands.filter(c => c.ty === at && usesVar(c.e, 'x'));
      for (const b of bodiesF) for (const i0 of initLeaves(at)) addSeed(2 + b.sz + 1, ['fold', L, i0, 'a', 'x', b.e], at);
    }
    // index loops: firstidx(n, i, body) (bodies may read the list via lget)
    const iCtx: Ctx[] = []; for (const c of topCtx) for (let i = 0; i < 4; i++) iCtx.push({ r: c.r, extra: { ...c.extra, i } });
    const bodiesI = enumerate({ vars: [...vars, ['i', 'num']], fns, ctxs: iCtx, mk, smax: o.smaxBody, cap: 30000, deadline: Math.min(deadline, Date.now() + 2500), nums: numL, strs: strL }).cands.filter(c => c.ty === 'bool');
    for (const b of bodiesI) for (const nn of [['llen', L], ...initLeaves('num')]) addSeed(2 + b.sz + (nn[0] === 'llen' ? 1 : 0), ['firstidx', nn, 'i', b.e], 'num');
  }
  // retry-style loops without lists: firstidx(n, i, body) with body over params
  {
    const iCtx: Ctx[] = []; rows.forEach((_, r) => { for (let i = 0; i < 3; i++) iCtx.push({ r, extra: { i } }); });
    if (!retFn && !nonFn.some(v => v[1].startsWith('L'))) {
      const bodiesI = enumerate({ vars: [...vars, ['i', 'num']], fns, ctxs: iCtx, mk, smax: o.smaxBody, cap: 30000, deadline: Math.min(deadline, Date.now() + 2500), nums: numL, strs: strL }).cands.filter(c => c.ty === 'bool');
      for (const b of bodiesI) for (const nn of initLeaves0(vars, numL)) addSeed(2 + b.sz, ['firstidx', nn, 'i', b.e], 'num');
    }
  }
  // ---- top enumeration
  const accept = (body: E): boolean => {
    const prog = retFn ? ['lam', lamParams.map(([n, t]) => [n, t]), body] : body;
    const run = interpOf(params, ret, prog);
    for (const d of done) { if (!sameObs(run(d.row), d.obs)) return false; }
    return true;
  };
  const r = enumerate({ vars, fns, ctxs: topCtx, mk, smax: o.smaxTop, cap: o.cap * 2, deadline: Date.now() + Number(process.env.TOPMS ?? 14000), nums: numL, strs: strL, seeds, target: { ty: rt, key: targetKey, accept } });
  if (!r.hit) return { prog: null, why: `no program within size ${o.smaxTop} (${r.n} candidates, ${seeds.size ? [...seeds.values()].reduce((s, a) => s + a.length, 0) : 0} loop seeds)` };
  return { prog: retFn ? ['lam', lamParams.map(([n, t]) => [n, t]), r.hit] : r.hit, why: 'ok' };
}
function initLeaves0(vars: [string, Ty][], numL: number[]): E[] { return [...[1, 2, 3, 4].map(x => ['lit', x]), ...vars.filter(v => v[1] === 'num').map(v => ['var', v[0]])]; }
