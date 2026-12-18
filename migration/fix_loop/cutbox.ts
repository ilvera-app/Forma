// fix_loop/cutbox.ts: cut1-style boxes (oracle regions, RS own nodes) built with the fast builder, with or without INPUT RELEVANCE per box.
// The box function for probing = the old REGION code (shape) with hole variables: needs inner values -> measurement only (labelled).
import { evalA, size, same } from '../toyworld/core1/core.ts';
import type { E, V, Env, T } from '../toyworld/core1/core.ts';
import type { Entry } from '../toyworld/core1/split.ts';
import { allBoxes, compose } from '../toyworld/cut1/cut.ts';
import type { Box } from '../toyworld/cut1/cut.ts';
import { relevance } from './relev.ts';
export function buildBoxesRel(gen: any, params: [string, T][], tree: Box, envs: Env[], probeEnvs: Env[], KS: number[], budget: number, ms: number, rel: boolean, stat: any) {
  const t0 = Date.now(); let checks = 0, looks = 0, maxDepth = 0; const built = new Map<number, E>(); let kUsed = 1;
  const valOf = (b: Box, es: Env[]) => es.map(env => evalA(b.e, env));
  const all = allBoxes(tree); const extra = new Map<string, number>();
  const val = new Map<number, V[]>(), pval = new Map<number, V[]>(); for (const b of all) { val.set(b.id, valOf(b, envs)); pval.set(b.id, valOf(b, probeEnvs)); }
  for (const b of all.slice().sort((a, c) => a.size - c.size)) {
    const left = ms - (Date.now() - t0), bl = budget - checks;
    if (left <= 0) return { e: null, cant: 'out of time', checks, looks, maxDepth, k: kUsed };
    if (bl <= 0) return { e: null, cant: 'out of checks', checks, looks, maxDepth, k: kUsed };
    let ctx: [string, T][] = [...params, ...b.holes.map((h, i) => [b.hv[i], h.t] as [string, T])];
    extra.clear(); if (process.env.ALLV === '1') { const anc = new Set<number>(); const mark = (x: Box): boolean => { if (x === b) return true; let r = false; for (const h of x.holes) if (mark(h)) r = true; if (r) anc.add(x.id); return r; }; mark(tree); const own = new Set(b.holes.map(h => h.id)); for (const o of all) if (o.id !== b.id && !anc.has(o.id) && !own.has(o.id) && o.id !== tree.id) { ctx.push(['__x' + o.id, o.t]); } for (const o of all) if (o.id !== b.id && !anc.has(o.id) && !own.has(o.id) && o.id !== tree.id) extra.set('__x' + o.id, o.id); }
    const mk = (es: Env[], vl: Map<number, V[]>) => es.map((env, q) => { const o: Env = { ...env }; b.holes.forEach((h, i) => { o[b.hv[i]] = vl.get(h.id)![q]; }); for (const [n, id] of extra) o[n] = vl.get(id)![q]; return o; });
    const benvs = mk(envs, val), penvs = mk(probeEnvs, pval);
    stat.inputs += ctx.length;
    if (rel && ctx.length > 1) {
      const f = (env: Env): V => evalA(b.shape, env);
      const r = relevance(ctx, penvs, f); const kept = ctx.filter(([n]) => r.keep.includes(n)); ctx = kept.length ? kept : ctx;
    }
    stat.kept += ctx.length; stat.boxes++;
    const wish = { ctx, rt: b.t, envs: benvs, entries: val.get(b.id)!.map(v => ({ k: 'eq', v } as Entry)) };
    const r = gen.build(wish, KS, bl, left); checks += gen.checks; looks += gen.looks; maxDepth = Math.max(maxDepth, gen.maxDepth);
    if (!r.e) return { e: null, cant: 'box: ' + (gen.cant ?? 'no way found'), checks, looks, maxDepth, k: kUsed };
    if (JSON.stringify(r.e).includes('__x')) { stat.foreign++; return { e: null, cant: 'box used a foreign variable (not composable)', checks, looks, maxDepth, k: kUsed }; }
    kUsed = Math.max(kUsed, r.k); built.set(b.id, r.e);
  }
  return { e: compose(tree, built), cant: null, checks, looks, maxDepth, k: kUsed };
}
