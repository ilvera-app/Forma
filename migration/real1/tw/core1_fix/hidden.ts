// The SAME hidden programs as toyworld/core1/formats.ts (copied logic; formats.ts runs on import so it cannot be imported).
// check: node hidden.ts 2  -> compares with ../core1/results/final_*.jsonl
import { genProg, runA, randArgs, size, rng, usesVar, ser, show } from '../core1/core.ts';
import type { Prog, V, Env } from '../core1/core.ts';
import { readFileSync, readdirSync } from 'node:fs';

export const BUCKETS: [string, number, number][] = [['small 3-5', 3, 5], ['mid 6-8', 6, 8], ['big 9-12', 9, 12]];
export function hiddenSet(PER: number, SEEDB: number): { pr: Prog; bucket: string; seed: number }[] {
  const out: { pr: Prog; bucket: string; seed: number }[] = []; const cnt: Record<string, number> = {};
  const R = rng(SEEDB * 7919);
  for (let tries = 0; out.length < PER * 3 && tries < 200000; tries++) {
    const pr = genProg(R, 3 + R.int(10)); const s = size(pr.body);
    const b = BUCKETS.find(([, lo, hi]) => s >= lo && s <= hi); if (!b || (cnt[b[0]] ?? 0) >= PER) continue;
    if (!pr.params.some(([n]) => usesVar(pr.body, n))) continue;
    const R2 = rng(tries + 17); const seenOut = new Set<string>(); let big = false;
    for (let i = 0; i < 200; i++) { const o = runA(pr, randArgs(pr, R2)); const k = ser(o); if (k.length > 4000) big = true; seenOut.add(k); }
    if (seenOut.size < 2 || big) continue;
    cnt[b[0]] = (cnt[b[0]] ?? 0) + 1; out.push({ pr, bucket: b[0], seed: SEEDB * 100000 + tries });
  }
  return out;
}
export const envOf = (pr: Prog, a: V[]): Env => { const e: Env = {}; pr.params.forEach(([n], i) => e[n] = a[i]); return e; };

if (process.argv[1]?.endsWith('hidden.ts')) {
  const seed = Number(process.argv[2] ?? 2);
  const hs = hiddenSet(60, seed);
  const dir = 'C:/Users/ilver/Desktop/AI/toyworld/core1/results/';
  const old: any[] = [];
  for (const f of readdirSync(dir)) if (f.startsWith('final_') && f.endsWith('.jsonl')) for (const l of readFileSync(dir + f, 'utf8').split('\n')) if (l.trim()) old.push(JSON.parse(l));
  let ok = 0; for (const o of old) if (show(hs[o.i].pr.body) === o.hidden) ok++;
  console.log(`hidden programs: ${hs.length}; same as core1 final (seed 2): ${ok}/${old.length}`);
}
