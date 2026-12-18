time: 2026-11-23T20:32:48.222Z
source: agent-acbdc94e1438e0b51.jsonl
(helper output, saved verbatim; not owner text)

# speed1: faster shared builder (same decisions, about 1.7x on big programs)

## Summary
1. Profile (one big build, 3 programs): the network forward pass was 54% of time. Then key making (ser) 11%, encoding 12%, GC 2%.
2. Fix: a ROW cache. Layers 1-2 of the network depend on one example row only, so the row result is cached by a text key (result type, entry, last 4 variables). Rows repeat a lot between sibling wishes and between rounds. A whole-wish cache also stays alive over rounds and programs. Wish keys are also cached on the objects.
3. The math is the same float32 order as before, so the numbers are bit for bit the same.
4. Identical check passed: 20 programs (10 small b1, 10 big b3), fixed check budget 1500 (MS=1e8, no wall cap). 0 programs differ: same built or not, same program text, same checks, same rounds, same WRONG count (0 vs 0).
5. Speed (CPU time, so other helpers do not blur it): big programs 1.70x (265 s to 156 s); small/mixed 1.33x CPU (91 s to 68 s). Checks per second: 39 to 68 (big), 36 to 54 (small).
6. Honest limit: not the 3x to 10x hoped for. After the fix the rest is spread out: network layer 3 (a miss still costs 147k multiplies), key making, move generation, evaluator calls. No single big cost is left.
7. Wish cache hit rate 73%, row cache hit rate 90% (one 1500-check program: 34.6k wish hits, 12.5k misses, 180k row hits, 21k misses).
8. "Batching many wishes in one matrix multiply" was NOT done. In plain JS it cannot keep the same float rounding, and the cache gives the saving. Real batching or WebAssembly would change the last digits, so decisions could differ. That is a possible next step only if you accept a re-check.
9. New parallel runner (par.ts) and QUICK-SIGNAL mode (quick.sh) work (smoke tested on 2 buckets).
10. Not changed: the old builder results are the same, and the old rule still holds that one process gives a different "random state" than several shards (the builder keeps one random generator over all programs of a process). So compare configs with the SAME number of shards.

## Identical-results check (fixed budget, base config, 20 programs)
| set | programs | differing | built orig / fast | WRONG orig / fast | checks orig / fast | CPU s orig / fast | speed-up (CPU) |
|---|---|---|---|---|---|---|---|
| b1 first 10 (size 3-11) | 10 | 0 | 7 / 7 | 0 / 0 | 3031 / 3031 | 90.7 / 68.1 | 1.33x |
| b3 first 10 (size 26-40) | 10 | 0 | 2 / 2 | 0 / 0 | 11463 / 11463 | 265.0 / 156.4 | 1.70x |

"Differing" compares per program: built, program text, can't-reason, checks, rounds, right. Wall ms: 3.0 vs 5.4 min (b1: 84 s vs 56 s; b3: 292 s vs 168 s), measured while other helpers were using the CPU, so CPU numbers are the fair ones.

Checks per second (wall): b3 39.2 to 68.3 (1.74x), b1 36.1 to 53.7 (1.49x). Ms per program (b3, mean): 29.2 s to 16.8 s (wall); CPU 26.5 s to 15.6 s.

Caveat on the test: only 2 of 10 big programs get built under the 1500-check budget, so the test mostly proves identical search paths (checks and "can't" reasons match on all 10), not many identical built programs. Built ones (9 total) have identical program text.

## Profile before (3 big programs)
| cost | share |
|---|---|
| network forward | 53.9% |
| ser (keys) | 8.0% |
| encoding (valB, Z, encodeWish) | about 12% |
| wish key | about 10% |
| evalA | 1.9% |
After: forward + row about 35% (layer 3 dominates what is left), key about 17%, GC 6-8%, evalA 5%.

## How to use
- Work in `toyworld/speed1/` (a copy of combo1 with the fix; results go to speed1/results). Set `NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules`.
- One run: `node run.ts <config> <bench b1..b4> <shard> <nshards> [perSet] [tag]`. Env: `MS` and `BUDGET` as before; `SLOW=1` switches the old network path back on (for checking); `STATS=1` prints cache hits; `QUICK=1` uses the fixed 10 (every 4th of 40). Rows now also have `cpuMs`.
- Fixed-budget (time-independent) run for comparisons: `MS=100000000 BUDGET=1500 node run.ts base b3 0 1 10 _tag`.
- Parallel: `node par.ts cfg1,cfg2 b1,b2,b3,b4 <procs> [perSet=40] [tag] [nshards=procs]`. Merged files `results/<cfg><tag>_<bench>_all.jsonl`, prints one summary line per config.
- QUICK-SIGNAL: `sh quick.sh cfg1,cfg2,cfg3 [procs=4] [tag=_q]`. 10 fixed programs per bucket (every 4th of each 40-list), always 5 shards (fixed, so the same programs and same result for any proc count), prints one line per config: `cfg | built 3-11: x/10 12-25: .. 26-40: .. 41-60: .. | WRONG | checks | cpu-s | checks/cpu-s | wall`. Default time cap MS=20000 per program. Work in worst case: 40 programs x 20 s = 800 CPU-s per config, so about 3.5 min per config with 4 processes (the limit is 2 processes per helper, so about 7 min per config at 2). Time cap makes quick runs slightly non-repeatable; use MS=100000000 for exact repeats. Smoke test done (2 buckets, tiny).
- Compare tool: `node cmpres.cjs fileA.jsonl fileB.jsonl` (prints differing programs, built, WRONG, checks/s, speed-up). Profile tool: `node --cpu-prof --cpu-prof-dir=prof run.ts ...` then `node profsum.cjs prof/<file>.cpuprofile`.
- `speed1/orig/` is the untouched combo1 code (paths fixed) used as the "before".

## Files (toyworld/speed1/)
fastfwd.ts (new: row/wish cache network), gen.ts (fwd hook, cached keys), enc.ts (copy of split1/enc.ts), run.ts (QUICK, cpuMs, STATS), par.ts, quick.sh, cmpres.cjs, profsum.cjs, orig/ (before), results/ (base_orig_b1_0, base_fast_b1_0, base_orig_b3_0, base_fast_b3_0 = the 20-program comparison), bench/, configs/, plug/. All other combo1 files copied unchanged.

## Next ideas (not done)
- Layer 3 (384x384) is the biggest piece left: WebAssembly or batched matrices could give maybe 2x more on the network but changes float rounding (needs a new identical check or acceptance that tiny differences may flip ties).
- Cheaper move generation and wish key building (per-row cached strings) for the remaining 1.3x.
- Nothing is running: my processes are finished.
