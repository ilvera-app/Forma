// fix_loop/loopsplit.ts: LOOPS WITH STATE as fold over the list with a RECORD STATE (all variables the loop changes).
// 30 GENERATED loop functions (real-shaped: sum/count/max/flag/join with conditions). Old program = black box (only run it).
// Method S (split): ask the old program for the outputs on PREFIXES of the input list -> state after each step (only when the return shows the state);
//   wish for the step function (acc, x, params) -> acc' from those traces (a small box), build it with the normal builder, put it in fold, init = out([]).
// Method W (whole): the normal builder on the whole program from outside rows (baseline).
// classes: V = return is the full state record (state visible); P = return is one var, the other var never feeds it (state visible after dropping the dead var);
//          H = return is one var, but it reads a hidden var (state NOT visible from outside) -> needs inner state = owner decision. We still try the visible part and let the check decide.
import { runA, compileB, same, show, size, rng, randArgs, toJ, REC, LN } from '../toyworld/core1/core.ts';
import type { Prog, V, E, T } from '../toyworld/core1/core.ts';
import { envOf } from '../toyworld/core1_fix/hidden.ts';
import { q1Edges } from '../toyworld/core1_fix/edges_q1.ts';
import { judgeEdges } from '../toyworld/core1_fix/edges_judge.ts';
import type { Entry } from '../toyworld/core1/split.ts';
import { Gen, CFG } from './gen.ts';
import { loadModel } from './model.ts';
import { writeFileSync } from 'node:fs';
const L = (v: any): E => ['lit', v], X = (n: string): E => ['var', n];
const A_T: [string, E, boolean][] = [   // [name, update of a, reads b?]
  ['sum', ['add', X('a'), X('x')], false], ['count_pos', ['if', ['lt', L(0), X('x')], ['add', X('a'), L(1)], X('a')], false],
  ['sum_above_n', ['if', ['lt', X('n'), X('x')], ['add', X('a'), X('x')], X('a')], false], ['max', ['if', ['lt', X('a'), X('x')], X('x'), X('a')], false],
  ['horner', ['add', ['mul', X('a'), L(2)], X('x')], false], ['abs_sum', ['if', ['lt', X('x'), L(0)], ['sub', X('a'), X('x')], ['add', X('a'), X('x')]], false],
  ['sum_scaled', ['add', X('a'), ['mul', X('x'), X('n')]], false], ['min_n', ['if', ['lt', X('x'), X('a')], X('x'), X('a')], false],
  ['sum_if_up', ['if', ['eq', X('b'), L('up')], ['add', X('a'), X('x')], X('a')], true], ['count_if_long', ['if', ['lt', L(2), ['slen', X('b')]], ['add', X('a'), L(1)], X('a')], true],
];
const B_T: [string, E][] = [
  ['last_dir', ['if', ['lt', X('a'), X('x')], L('up'), L('dn')]], ['join_neg', ['if', ['lt', X('x'), L(0)], ['cat', X('b'), L('-')], X('b')]],
  ['join_all', ['cat', X('b'), L('.')]], ['keep', X('b')], ['flag_big', ['if', ['lt', X('n'), X('x')], L('big'), X('b')]],
];
type Spec = { name: string; cls: 'V' | 'P' | 'H'; pr: Prog; stepParams: boolean };
function gen(count: number): Spec[] {
  const R = rng(4242); const out: Spec[] = []; let tries = 0;
  while (out.length < count && tries++ < 2000) {
    const cls: 'V' | 'P' | 'H' = out.length % 6 < 4 ? 'V' : out.length % 6 === 4 ? 'P' : 'H';
    const pickA = A_T.filter(t => cls === 'V' ? true : cls === 'H' ? t[2] : !t[2]); const at = pickA[R.int(pickA.length)];
    const bt = B_T[R.int(B_T.length)];
    const a0 = [0, 0, 1, -5][R.int(4)]; const usesN = JSON.stringify([at[1], bt[1]]).includes('"n"');
    const params: [string, T][] = [['xs', LN], ...(usesN ? [['n', 'num'] as [string, T]] : [])];
    const fold: E = ['fold', X('xs'), ['rec', [['a', L(a0)], ['b', L('')]]], 'acc', 'x', ['let', 'a', ['get', X('acc'), 'a'], ['let', 'b', ['get', X('acc'), 'b'], ['rec', [['a', at[1]], ['b', bt[1]]]]]]];
    const body: E = cls === 'V' ? fold : ['get', fold, 'a'];
    out.push({ name: `${cls}_${at[0]}__${bt[0]}_${out.length}`, cls, pr: { params, ret: cls === 'V' ? REC : 'num', body }, stepParams: usesN });
  }
  return out;
}
const model = loadModel('C:/Users/ilver/Desktop/AI/toyworld/scale1/out/model_W2D3.json'); CFG.cache = true;
const G: any = new Gen(model);
const KS = [1, 2, 4], BUDGET = Number(process.env.BUDGET ?? 1500), MS = Number(process.env.MS ?? 20000);
function stats(pr: Prog, built: E) {   // judge: 2000 fresh + edges
  const R = rng(99); const cand: Prog = { params: pr.params, ret: pr.ret, body: built }; const g = compileB(cand);
  const ins: V[][] = []; for (let i = 0; i < 2000; i++) ins.push(randArgs(pr, R)); ins.push(...judgeEdges(pr));
  for (const a of ins) { let w: V; try { w = runA(pr, a); } catch { continue; } let o: V; try { o = runA(cand, a); } catch { return 'threw on ' + JSON.stringify(a.map(toJ)); } if (!same(o, w) || !same(g(...a), w)) return 'differs on ' + JSON.stringify(a.map(toJ)).slice(0, 150) + ' want ' + JSON.stringify(toJ(w)) + ' got ' + JSON.stringify(toJ(o)); }
  return null;
}
const specs = gen(Number(process.env.N ?? 30)); const rows: any[] = [];
for (const sp of specs) {
  const pr = sp.pr; const oracle = (a: V[]) => runA(pr, a); const t0 = Date.now(); const row: any = { name: sp.name, cls: sp.cls, size: size(pr.body), hidden: show(pr.body).slice(0, 200) };
  const R = rng(77 + rows.length); let asked = 0;
  const ask = (a: V[]) => { asked++; return oracle(a); };
  // ---- Method W: whole ----
  if (process.env.NOW !== '1') { const q1 = q1Edges(pr); const rw: V[][] = []; for (let i = 0; i < 12 && i < q1.length; i++) rw.push(q1[Math.floor(i * q1.length / 12)]); while (rw.length < 16) rw.push(randArgs(pr, R));
    const pool: V[][] = [...q1]; for (let i = 0; i < 1500; i++) pool.push(randArgs(pr, R)); const pout = pool.map(oracle); let outs = rw.map(oracle); let built: E | null = null, cant: string | null = null;
    for (let round = 0; round < 8; round++) {
      const wish = { ctx: pr.params.map(([n, t]: any) => [n, t] as [string, any]), rt: pr.ret, envs: rw.map(a => envOf(pr, a)), entries: outs.map(v => ({ k: 'eq', v } as Entry)) };
      const r = G.build(wish, KS, BUDGET, MS); if (!r.e) { cant = G.cant ?? 'no way'; built = null; break; } built = r.e;
      const cand: Prog = { params: pr.params, ret: pr.ret, body: built }; const cex: [V[], V][] = [];
      for (let i = 0; i < pool.length && cex.length < 3; i++) { let o: V; try { o = runA(cand, pool[i]); } catch { o = '<t>'; } if (!same(o, pout[i])) cex.push([pool[i], pout[i]]); }
      if (!cex.length) break; if (round === 7) { cant = 'too many rounds'; built = null; break; } for (const [a, w] of cex) { rw.push(a); outs = [...outs, w]; }
    }
    row.W = { built: !!built, cant, wrong: built ? stats(pr, built) : null, ms: Date.now() - t0 };
  } else row.W = { built: false, cant: 'skipped', wrong: null, ms: 0 };
  // ---- Method S: split into fold + step box ----
  { const t1 = Date.now(); const stateT: T = sp.cls === 'V' ? REC : 'num';
    const hasN = sp.stepParams;
    const stepEnvs: any[] = [], stepOuts: V[] = []; let initV: V | null = null; let ok = true; let note = '';
    const mkRow = (a: V[]) => { const xs = a[0] as V[]; const n = hasN ? a[1] : undefined; const pre = (k: number) => { try { return ask(hasN ? [xs.slice(0, k), n] : [xs.slice(0, k)]); } catch { return undefined; } };
      const s0 = pre(0); if (s0 === undefined) return; if (initV === null) initV = s0; else if (!same(initV, s0)) { ok = false; note = 'init differs'; }
      let prev = s0; for (let k = 1; k <= Math.min(xs.length, 5); k++) { const s = pre(k); if (s === undefined) return; const env: any = { acc: prev, x: xs[k - 1] }; if (hasN) env.n = n; stepEnvs.push(env); stepOuts.push(s); prev = s; } };
    const q1 = q1Edges(pr); for (let i = 0; i < 8 && i < q1.length; i++) mkRow(q1[Math.floor(i * q1.length / 8)]); for (let i = 0; i < 24; i++) mkRow(randArgs(pr, R));
    const pool: V[][] = [...q1]; for (let i = 0; i < 1500; i++) pool.push(randArgs(pr, R)); const pout = pool.map(oracle);
    let built: E | null = null, cant: string | null = null; let stepSize = 0;
    if (!ok || initV === null || !stepEnvs.length) { cant = note || 'no traces'; }
    else {
      const seen = new Set<string>(); const E2: any[] = [], O2: V[] = []; stepEnvs.forEach((e, i) => { const k = JSON.stringify([Object.values(e).map(toJ), toJ(stepOuts[i])]); if (!seen.has(k)) { seen.add(k); E2.push(e); O2.push(stepOuts[i]); } });
      let envs = E2.slice(0, 40), outs = O2.slice(0, 40); if (process.env.DBG) console.log(JSON.stringify(envs.slice(0, 12).map((e, i) => [Object.values(e).map(toJ), toJ(outs[i])])));
      const ctx: [string, T][] = [['acc', stateT], ['x', 'num'], ...(hasN ? [['n', 'num'] as [string, T]] : [])];
      for (let round = 0; round < 6; round++) {
        const r = G.build({ ctx, rt: stateT, envs, entries: outs.map(v => ({ k: 'eq', v } as Entry)) }, KS, BUDGET, MS);
        if (!r.e) { cant = 'step box: ' + (G.cant ?? 'no way'); built = null; break; }
        stepSize = size(r.e);
        const iv: any = initV; const initE: E = sp.cls === 'V' ? ['rec', [['a', L(iv.a)], ['b', L(iv.b)]]] : L(iv);
        built = ['fold', X('xs'), initE, 'acc', 'x', r.e];
        const cand: Prog = { params: pr.params, ret: pr.ret, body: built }; const cex: [V[], V][] = [];
        for (let i = 0; i < pool.length && cex.length < 3; i++) { let o: V; try { o = runA(cand, pool[i]); } catch { o = '<t>'; } if (!same(o, pout[i])) cex.push([pool[i], pout[i]]); }
        if (!cex.length) break; if (round === 5) { cant = 'too many rounds'; built = null; break; }
        for (const [a] of cex) { const n0 = stepEnvs.length; mkRow(a); for (let i = n0; i < stepEnvs.length; i++) { envs.push(stepEnvs[i]); outs.push(stepOuts[i]); } }
      }
    }
    row.S = { built: !!built, cant, stepSize, wrong: built ? stats(pr, built) : null, ms: Date.now() - t1, asked, prog: built ? show(built).slice(0, 300) : null };
  }
  rows.push(row); console.log(sp.name, 'size', row.size, '| W', row.W.built ? (row.W.wrong ? 'WRONG' : 'built') : "can't", '| S', row.S.built ? (row.S.wrong ? 'WRONG' : 'built') : "can't (" + row.S.cant + ')', row.S.ms + 'ms', row.S.prog ?? '');
}
writeFileSync(process.env.OUT ?? 'results/loops.json', JSON.stringify(rows, null, 1));
for (const c of ['V', 'P', 'H']) { const r = rows.filter(x => x.cls === c); const f = (m: string) => `built ${r.filter(x => x[m].built && !x[m].wrong).length} WRONG ${r.filter(x => x[m].built && x[m].wrong).length} can't ${r.filter(x => !x[m].built).length}`; console.log(c, 'n', r.length, '| W:', f('W'), '| S:', f('S')); }
