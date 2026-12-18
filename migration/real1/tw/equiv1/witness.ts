// equiv1/witness.ts: concrete witnesses (inputs where two programs differ), checked by BOTH core1 evaluators.
import { evalA, compileB, same, rng, randArgs, toJ } from '../core1/core.ts';
import type { E, V, Prog } from '../core1/core.ts';
import { judgeEdges } from '../core1_fix/edges_judge.ts';
import { q1Edges } from '../core1_fix/edges_q1.ts';
import { judge3Edges } from '../core1_fix2/judge3.ts';

export const safeNames = (e: any): any => {
  if (!Array.isArray(e)) return e;
  switch (e[0]) {
    case 'var': return ['var', String(e[1]).replace('@', 'Q'), ...e.slice(2)];
    case 'map': case 'filter': return [e[0], safeNames(e[1]), String(e[2]).replace('@', 'Q'), safeNames(e[3])];
    case 'fold': return ['fold', safeNames(e[1]), safeNames(e[2]), String(e[3]).replace('@', 'Q'), String(e[4]).replace('@', 'Q'), safeNames(e[5]), ...e.slice(6)];
    case 'rec': return ['rec', e[1].map(([f, x]: [string, E]) => [f, safeNames(x)])];
    case 'lit': return e;
    default: return e.map((x: any, i: number) => i > 0 && Array.isArray(x) ? safeNames(x) : x);
  }
};
export const safeProg = (p: Prog): Prog => ({ params: p.params, ret: p.ret, body: safeNames(p.body) });
const envOf = (p: Prog, a: V[]) => { const e: any = {}; p.params.forEach(([n], i) => e[n] = a[i]); return e; };
export const runAny = (f: () => V): V | undefined => { try { return f(); } catch { return undefined; } };
export function pools(A: Prog, B: Prog, nRand = 3000, seed = 11): V[][] {
  const out: V[][] = [];
  for (const f of [() => q1Edges(A), () => q1Edges(B), () => judgeEdges(A), () => judge3Edges(A)]) { try { for (const x of f()) out.push(x); } catch { /* ignore */ } }
  const R = rng(seed); for (let i = 0; i < nRand; i++) out.push(randArgs(A, R));
  return out;
}
// find a witness; returns input or null. Both evaluators must show the SAME difference.
export function findWitness(A: Prog, B: Prog, inputs?: V[][]): V[] | null {
  const sa = safeProg(A), sb = safeProg(B);
  const fA = compileB(sa), fB = compileB(sb);
  for (const a of inputs ?? pools(A, B)) {
    const ra = runAny(() => fA(...a)), rb = runAny(() => fB(...a));
    if (ra === undefined || rb === undefined) continue;
    if (!same(ra, rb)) {
      const xa = runAny(() => evalA(sa.body, envOf(sa, a))), xb = runAny(() => evalA(sb.body, envOf(sb, a)));
      if (xa !== undefined && xb !== undefined && !same(xa, xb) && same(xa, ra) && same(xb, rb)) return a;
    }
  }
  return null;
}
// check a claimed witness with both evaluators
export function witnessOk(A: Prog, B: Prog, a: V[]): boolean {
  const sa = safeProg(A), sb = safeProg(B);
  const ra = runAny(() => compileB(sa)(...a)), rb = runAny(() => compileB(sb)(...a));
  const xa = runAny(() => evalA(sa.body, envOf(sa, a))), xb = runAny(() => evalA(sb.body, envOf(sb, a)));
  return ra !== undefined && rb !== undefined && xa !== undefined && xb !== undefined && !same(ra, rb) && !same(xa, xb);
}
export const showVal = (v: V) => JSON.stringify(toJ(v));
