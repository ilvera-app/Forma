// fix_loop/relev.ts: INPUT RELEVANCE from behaviour. For each input v of a box: take probe rows, replace v's value by the value v has in another row
// (same type), ask the function (old program / old region) again; v "matters" if the output ever changes. Rank by change rate. Drop the rest.
// A proposal only: the builder still checks everything; a wrongly dropped input shows up as a counter-example later (and the full ctx is the fallback).
import { same, rng } from '../toyworld/core1/core.ts';
import type { V, Env, T } from '../toyworld/core1/core.ts';
export type Rel = { keep: string[]; rate: Record<string, number>; probes: number };
// f: environment -> value (may throw). envs: probe rows (full envs over all ctx names). ctx: [name, type].
export function relevance(ctx: [string, T][], envs: Env[], f: (e: Env) => V, trials = 3, maxRows = 80, seed = 5): Rel {
  const R = rng(seed); const rate: Record<string, number> = {}; let probes = 0;
  const rows = envs.slice(0, maxRows);
  for (const [n] of ctx) {
    let ch = 0, tot = 0;
    for (let i = 0; i < rows.length; i++) for (let t = 0; t < trials; t++) {
      const j = R.int(envs.length); const alt = envs[j][n]; if (same(alt, rows[i][n])) continue;
      let a: V, b: V; try { a = f(rows[i]); b = f({ ...rows[i], [n]: alt }); } catch { ch++; tot++; continue; }
      tot++; probes++; if (!same(a, b)) ch++;
    }
    rate[n] = tot ? ch / tot : 1;   // no probe possible (all rows equal on v) -> keep
  }
  const keep = ctx.map(([n]) => n).filter(n => rate[n] > 0);
  return { keep, rate, probes };
}
