// real1/rebuild.ts: REBUILD each function from its wish (black box oracle only). Builder = long2/edge1 CEGIS builder:
// bottom-up enumerator over the core ideas, library of already rebuilt functions (ranked from behaviour), questions to the old code
// (random pool, type-order edge pool, candidate-literal + flip questions (Q4), cross boundary questions (edge1)), counterexample rounds.
import { writeFileSync, readFileSync, existsSync } from 'node:fs';
import { runA, compileB, same, rng, randArgs, ser, size, show } from './tw/core1/core.ts';
import type { Prog, V, E, T } from './tw/core1/core.ts';
import { enumerateMulti } from './tw/long2/enum_lib.ts';
import type { Spec } from './tw/long2/enum_lib.ts';
import { envOf } from './tw/core1_fix/hidden.ts';
import { q4Questions } from './tw/core1_fix2/q45.ts';
import { edgeQuestions, numBoundary, crossQuestions, NUM_CORE } from './tw/edge1/edgegen.ts';
import { loadModels, makeWish, rankLib } from './tw/long2/rank.ts';
import type { LibFn } from './tw/long2/rank.ts';
import { loadRows, inline, showE, HERE } from './lib.ts';
import type { Fns } from './lib.ts';
import { readFn } from './read.ts';

export const SMAX = Number(process.env.SMAX ?? 8);
const NPOOL = 1500, K = 6, NPROBE = 24, MAXDQ = 8, MAXCEX = 3, ROUNDS = 60;
const TYPES: T[] = ['num', 'bool'];
const maxList = 0;
export type Built = { ret?: string | null; id: number; status: 'built' | 'cant'; e: E | null; why: string | null; tier: number; libUsed: number[]; ms: number; queries: number; cands: number; rounds: number };

// behaviour-only pool of questions (no code constants): type edges + constants FOUND by READ, crossed over parameters
function mkPool(params: [string, T][], consts: number[], R: ReturnType<typeof rng>): V[][] {
  const NV = numBoundary(consts);
  const core = [...NUM_CORE, ...consts.slice(0, 6)];
  const out: V[][] = [];
  const slots = params.map(([, t], j) => ({ vals: t === 'bool' ? [true, false] : NV as any[], core: t === 'bool' ? [true, false] : core as any[], set: (q: V[], v: any) => { q[j] = v; } }));
  const base = () => params.map(([, t]) => (t === 'bool' ? false : 0)) as V[];
  out.push(...crossQuestions<V[]>(base, slots, R, { budget: 1200 }));
  if (params.length === 1) for (const v of NV) out.push([v]);
  const seen = new Set<string>(); return out.filter(a => { const k = a.map(ser).join('|'); if (seen.has(k)) return false; seen.add(k); return true; });
}

export function buildFn(id: number, params: [string, T][], ret: T, oracleRaw: (a: V[]) => any, consts: number[], lib: LibFn[], libFns: Fns, tier: number, extra: number, seed: number, CAP: number) {
  const dummy: E = consts.slice(0, 12).reduceRight((acc: E, c) => ['add', ['lit', c], acc] as E, ['lit', 0] as E);   // only a holder for the constants READ found
  const pr: Prog = { params, ret, body: dummy };
  const oracle = (a: V[]) => oracleRaw(a);
  const libSpec = lib.map(l => ({ name: l.id as any, ptypes: l.ptypes, ret: l.ret, fn: l.fn }));
  const inlCand = (e: E): E => inline(libFns, e);
  const mkProg = (e: E): Prog => ({ params, ret, body: inlCand(e) });
  const safe = (p: Prog, a: V[]): V => { try { return runA(p, a); } catch { return { __err: 1 } as any; } };
  const safeO = (a: V[]): V | undefined => { try { const o = oracle(a); return (o && (o as any).__err) ? undefined : o; } catch { return undefined; } };
  const Rq = rng(seed + 5), Rp = rng(seed + 7), Rq4 = rng(seed + 9), Rpool = rng(seed + 6);
  const rpool: V[][] = []; for (let i = 0; i < NPOOL; i++) rpool.push(randArgs(pr, Rpool));
  const edges = mkPool(params, consts.slice(0, extra > 0 ? 24 : 12), Rpool);
  const pool = [...edges, ...rpool]; const probePoolEdges = edges.length;
  const E: V[][] = [randArgs(pr, Rq), randArgs(pr, Rq)]; let EO = E.map(a => oracle(a));
  const asked = new Map<string, V>();
  const ask = (a: V[]) => { const k = a.map(ser).join('|'); let o = asked.get(k); if (o === undefined) { const r = safeO(a); o = r === undefined ? ({ __err: 1 } as any) : r; asked.set(k, o); } return o; };
  E.forEach(ask);
  let cands = 0; const t00 = Date.now();
  const out = (e: E | null, why: string | null, rounds: number) => ({ e, why, queries: asked.size, cands, ms: Date.now() - t00, rounds });
  const extraNums = consts.slice(0, extra);
  const build = (probes: V[][], k: number) => {
    const spec: Spec = { params, ret, inputs: [...E, ...probes].map(a => envOf(pr, a)), nEx: E.length, outs: EO, props: [], banned: new Set(), lib: libSpec, types: TYPES, extraNums };
    return enumerateMulti(spec, CAP, SMAX, k);
  };
  for (let round = 0; round < ROUNDS; round++) {
    const probes: V[][] = []; const nE = Math.min(probePoolEdges, NPROBE / 2);
    for (let i = 0; i < NPROBE; i++) probes.push(i < nE ? pool[Rp.int(probePoolEdges)] : pool[probePoolEdges + Rp.int(pool.length - probePoolEdges)]);
    let b = build(probes, K); cands += b.cands;
    if (!b.e) { b = build([], 1); cands += b.cands; }
    if (!b.e) return out(null, b.why ?? 'none', round + 1);
    if (cands > 4 * CAP) return out(null, 'out of time (all rounds)', round + 1);
    let C = b.all.map(x => ({ e: x.e, size: x.size, p: mkProg(x.e) }));
    if (C.length > 1) {
      const S: V[][] = [...probes]; for (let i = 0; i < 400; i++) S.push(pool[Rp.int(pool.length)]);
      for (let q = 0; q < MAXDQ && C.length > 1; q++) {
        let best = -1, bestH = 0;
        for (let i = 0; i < S.length; i++) {
          const cnt = new Map<string, number>(); for (const c of C) { const k = ser(safe(c.p, S[i])); cnt.set(k, (cnt.get(k) ?? 0) + 1); }
          if (cnt.size < 2) continue; let H = 0; for (const n of cnt.values()) { const p = n / C.length; H -= p * Math.log2(p); }
          if (H > bestH) { bestH = H; best = i; }
        }
        if (best < 0) break;
        const a = S[best]; const o = ask(a); E.push(a); EO = [...EO, o];
        C = C.filter(c => same(safe(c.p, a), o));
      }
      if (!C.length) continue;
    }
    const main = C[0];
    const cex: [V[], V][] = [];
    const tryCex = (a: V[]): boolean => {
      const o = ask(a); if ((o as any).__err) return false; if (same(safe(main.p, a), o)) return false;
      cex.push([a, o]); return cex.length >= MAXCEX;
    };
    for (const a of pool) if (tryCex(a)) break;
    if (!cex.length) for (const a of q4Questions(pr, main.p.body, Rq4)) if (tryCex(a)) break;
    if (!cex.length) for (const a of edgeQuestions(pr, [dummy, main.p.body], Rq4)) if (tryCex(a)) break;
    if (!cex.length) return out(main.e, null, round + 1);
    for (const [a, o] of cex) { E.push(a); EO = [...EO, o]; }
  }
  return out(null, 'too many rounds', ROUNDS);
}

if (process.argv[1]?.endsWith('rebuild.ts')) {
  const [, , SH = '0', NS = '1', ONLY = ''] = process.argv;
  const MODEL = loadModels();
  const rows = loadRows().filter(r => r.obj);
  const results: Built[] = []; const libFns: Fns = new Map(); const lib: LibFn[] = []; const libKey = new Map<string, number>();
  const wishes: any = {};
  const only = ONLY ? new Set(ONLY.split(',').map(Number)) : null;
  const tAll = Date.now();
  for (const r of rows) {
    if (only && !only.has(r.id)) continue;
    const t0 = Date.now();
    const { wish, oracle } = readFn(r);          // READ again here so queries are counted in the same run (the wish file is also written by read.ts)
    const params: [string, T][] = wish.params.map(p => [p.name, p.type as T]);
    const res: Built = { ret: wish.ret, id: r.id, status: 'cant', e: null, why: null, tier: 0, libUsed: [], ms: 0, queries: wish.queries, cands: 0, rounds: 0 };
    if (wish.cant || !wish.ret || !oracle) { res.why = wish.cant ?? 'READ failed'; res.ms = Date.now() - t0; results.push(res); continue; }
    const oracleV = (a: V[]) => oracle(a as number[]);
    const wishR = makeWish(params, wish.ret as T, (a: V[]) => { const o = oracle(a as number[]); return o; });
    const ranked = rankLib(MODEL, wishR, lib);
    const tiers: { l: number; x: number; cap: number }[] = [{ l: 5, x: 0, cap: 150000 }, { l: 5, x: 4, cap: 300000 }, { l: 5, x: 10, cap: 800000 }, { l: 15, x: 24, cap: 1500000 }];
    let last: any = null;
    for (let ti = 0; ti < tiers.length; ti++) {
      const { l, x, cap } = tiers[ti];
      const pick = ranked.slice(0, l).map(q => q.g);
      const b = buildFn(r.id, params, wish.ret as T, oracleV, wish.consts, pick, libFns, ti + 1, x, 1000 + r.id, cap);
      res.queries += b.queries; res.cands += b.cands; last = b; res.tier = ti + 1;
      if (b.e) { res.status = 'built'; res.e = b.e; break; }
      // the first tiers only fail by size / time; a different library or extra constants may help
      if (ti === tiers.length - 1 || !b.why) break;
    }
    if (res.status !== 'built') res.why = last?.why ?? 'none';
    if (res.e) {
      const used = new Set<number>(); const walk = (e: any) => { if (!Array.isArray(e)) return; if (e[0] === 'lit') return; if (e[0] === 'call') used.add(Number(e[1])); e.forEach(walk); }; walk(res.e);
      res.libUsed = [...used];
      // register in the library (only a new behaviour gets a new library slot)
      libFns.set(r.id, { params, body: res.e });
      const probes = (() => { const R = rng(4242); return Array.from({ length: 200 }, () => randArgs({ params, ret: wish.ret as T, body: ['lit', 0] }, R)); })();
      const fn = compileB({ params, ret: wish.ret as T, body: inline(libFns, res.e) });
      const key = params.map(p => p[1]).join(',') + '|' + probes.map(a => { try { return ser(fn(...a)); } catch { return 'E'; } }).join(';');
      if (!libKey.has(key)) { libKey.set(key, r.id); lib.push({ id: r.id, ptypes: params.map(p => p[1]), ret: wish.ret as T, fn: (...a: V[]) => fn(...a), ver: 0 }); }
    }
    res.ms = Date.now() - t0; results.push(res); writeFileSync(HERE + `/out/built_${SH}.partial.json`, JSON.stringify(results));
    if (r.id % 10 === 0 || res.status === 'cant') console.log(r.id, res.status, res.tier, (res.e ? showE(res.e) : res.why), res.ms + 'ms', 'lib', lib.length);
  }
  writeFileSync(HERE + `/out/built_${SH}.json`, JSON.stringify(results));
  console.log('REBUILD done', results.length, 'built', results.filter(r => r.status === 'built').length, 'cant', results.filter(r => r.status === 'cant').length, 'ms', Date.now() - tAll);
}
