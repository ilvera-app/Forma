time: 2026-11-23T22:23:29.540Z
source: agent-a82f7f1f4c785ffe5.jsonl
(helper output, saved verbatim; not owner text)

# selfplay1: does the picker learn from its own solved programs? (2026-11-23 night, CPU, 2 rounds, SMALL scale)

## Summary
1. Built "expert iteration" end to end: new pool, builder with long budget, own solutions turned into training records, fine-tune, bench. All of it runs.
2. Scale was cut hard: the PC got crowded (limit 2 processes) and my first 45-minute pool run was killed by another helper. Pool per round = 80 programs (not 300), long budget = 5000 checks / 40 s (3.3x normal, not 5-10x).
3. Round 1 (base picker): solved 27 of 80 pool programs. Round 2 (picker 1): solved 26 of 80. Solve rate did NOT rise.
4. New records: 557 (round 1) and 461 (round 2) from own solutions. Old data is 550k. So the new data is about 0.1%, even repeated 20x.
5. In 94% of solved programs the builder's tree differs from the generator's tree (so the records are really new). Own solutions: 26 and 23 programs.
6. Fine-tuned pickers are not better on single steps (test top-1 A all: base 84.0, round 1 83.8, round 2 83.8; control 83.7 / 83.7).
7. Quick bench (10 per bucket) at normal budget: base, round 1 self, round 2 self, round 2 control all built 13-14 of 40. No difference.
8. Full bench (40 per bucket) was NOT run (out of time). PASS_LINES P3-P6 are therefore not tested. P1 fails (no rise). P2 not met: 1 WRONG in base, round-1 self and round-2 self quick runs, 3 WRONG in pool 2 (see Limits).
9. Verdict: NOT shown that own solutions help. With this tiny amount of new data, nothing changed in either direction. This is "too small to tell", not "it does not work".
10. Next if wanted: much bigger pool (about 2000+ programs, needs many CPU hours or GPU = owner's money, not spent), and a longer-time builder to get more big solutions. Only 3 of 33 solved programs in 26-40 so far.

## Pool solve rate (long budget MS 40000, BUDGET 5000, 80 programs of sizes 12-40; pool 1 and pool 2 are different programs, same generator)
| round | picker | built | WRONG | 12-25 | 26-40 | new records (own) | records from a tree different from generator | control records (same programs, generator tree) |
|---|---|---|---|---|---|---|---|---|
| 1 | base W2D3 | 27/80 | 1 | 26/64 | 1/16 | 557 | 529 | 432 |
| 2 | round-1 self picker | 26/80 | 3 | 24/63 | 2/17 | 461 | 416 | 402 |
Pool is mostly 12-25 (generator size skew). Only WRONG programs are left out of training records.

## Fine-tune (base W2D3 + new samples repeated 20x, plus 100k random old samples, 2 epochs, lr 3e-4; 0.3-0.9 min each)
Held-out single-step test (scale1 test shards, 26-40), top-1 %:
| picker | new samples | A all | B all | A big | B big | size err big |
|---|---|---|---|---|---|---|
| base | - | 84.0 | 81.9 | 76.5 | 75.4 | 6.56 |
| r1 self | 521 | 83.8 | 81.6 | 76.4 | 75.2 | 6.39 |
| r1 control | 390 (x27) | 83.7 | 81.5 | 76.3 | 75.6 | 6.54 |
| r2 self (r1+r2 data) | 894 | 83.8 | 81.7 | 76.2 | 75.2 | 6.45 |
| r2 control | 773 (x24) | 83.7 | 81.6 | 76.4 | 75.4 | 6.56 |
Control = generator's true tree for the same solved programs (same inputs), same recipe.

## Quick bench at NORMAL budget (MS 20000, BUDGET 1500; 10 fixed programs per bucket; signal only)
| picker | 3-11 | 12-25 | 26-40 | 41-60 | total /40 | WRONG |
|---|---|---|---|---|---|---|
| base | 6 | 4 | 4 | 0 | 14 | 1 |
| r1 self | 6 | 3 | 4 | 0 | 13 | 1 |
| r1 control | 6 | 3 | 3 | 1 | 13 | 0 |
| r2 self | 6 | 3 | 4 | 0 | 13 | 1 |
| r2 control | 6 | 3 | 4 | 0 | 13 | 0 |
Differences are 1 program = inside noise (+-3 in 40).

## PASS_LINES (file written before benches; not changed)
P1 solve rate rises: FAIL (27 -> 26 of 80). P2 0 WRONG: not met (base 1 and r1/r2 self 1 each in quick; control 0). P3, P4, P5, P6: NOT RUN (no full bench; quick shows no gain, so P3 (1.5x base) and P4 (+3 over control) would almost surely fail). Verdict rule gives: own solutions NOT shown to help.

## Limits
- Tiny scale (80-program pools, 3.3x budget, one seed, one fine-tune recipe, 2 epochs). Fine-tune, not full retrain (full W2D3 train is about 30 min on 16 cores; not affordable with 2 processes).
- Round-2 pool rate is on a different pool than round 1 (noise about +-4 programs).
- The quick bench has 40 programs total; 1 program = 2.5 points.
- WRONG cases: the quick-bench ones (base and self) are the known control-character edge ("\u0000" input in b3). In pool 2: two of the three are the same edge; one (size 19, "hello world": want [13,...] got [3,...]) is a real mistake of the builder on a random input. Pool run 1 WRONG: lone-surrogate edge. The WRONG programs were never used as training records.
- My first 45-minute pool run was killed by another helper's process kill (they said killed "run.ts" processes). I restarted at reduced size.
- Only this helper's own processes were started; all finished (none left running).

## Files and re-run (toyworld/selfplay1/)
PASS_LINES.md; pool.ts (make pool file from data/pool<R>_*.prog.jsonl, which came from data1/gen.ts seeds 30000+/31000+ with TOL=3 sizes 12-40; no bench duplicates); recs.ts (builder's own solutions -> data1-format records, plus control); ft.py (fine-tune); run.ts (patched: POOLFILE env, saves builtE, writes after every program); par.ts, quick.sh (copied speed1 bench, paths changed); dump.ts (from scale1); configs/; data/ (pools, records, logs, quick1.log, quick2.log); results/ (all rows); out/ (fine-tuned models + metrics); feat/.
Re-run one round: `POOLFILE=<abs>/data/pool1.json MS=40000 BUDGET=5000 node par.ts base pool1 2 80 _r1 2`; `node recs.ts 1 results/base_r1_pool1_all.jsonl data/r1`; `DDIR=data/ node dump.ts r1_self feat/r1_self`; `python ft.py r1_self r1_self 20 100000 2`; `sh quick.sh base,r1_self,r1_ctl 2 _q` (NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules).

