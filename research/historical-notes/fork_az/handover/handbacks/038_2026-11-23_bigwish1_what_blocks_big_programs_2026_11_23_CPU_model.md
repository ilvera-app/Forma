time: 2026-11-23T18:11:41.185Z
source: agent-a737284975e504ca0.jsonl
(helper output, saved verbatim; not owner text)

# bigwish1: what blocks big programs (2026-11-23, CPU, model scale1 W2D3)
(Written by helper agent; main session should save as toyworld/bigwish1/REPORT.md. I did not write REPORT.md myself. No process of mine is running now.)

## Summary
1. Baseline A0 reproduces scale1: big 40 built 7 and 6 (two runs), 1 WRONG each time. Hidden 60: 46 and 46, 0 WRONG.
2. MORE TIME does NOT help. 100 s cap + 5x budget: built 8 and 8 (A0 was 7 and 6). "Out of time" just turns into "no legal move" / "too deep". Mean time per program went 16 s -> 72-116 s for the same result.
3. FIRST MOVES are NOT the blocker. Oracle true root idea: built 7 (same as A0). Oracle true idea at 2 levels: 3. Oracle true idea at EVERY node: 3. Forcing the true idea does not help (measurement only, uses the old program).
4. With the true idea forced everywhere, 31 of 40 still die at "no legal move". The generator cannot BUILD the candidate for the right idea. Failed nodes (count of events): list 61, map 51, lcat 43, lget 19, filter 11, mod/sindex/fold 20. Mostly list literals, map/filter, lcat of two unknown parts, lget: these need pieces (sibling list, lambda source list, cut point) that come from a HAND-BUILT bank of up to 3-4 nodes. Big programs need bigger pieces.
5. In the failures "out of time", the search does 400-1300 checks and about 25,000 network passes in 20 s, depth up to 21: it wanders deep into hopeless branches after one bad choice.
6. A3 (learned VALUE score, wish-only, my proposal): big 40 built 8 and 8, 0 WRONG; hidden 60 built 49 and 49, 0 WRONG. About +1 on big (inside noise), +3 on hidden. FAILS the pass line.
7. A4 (BANKMATCH, a wish-only bottom-up idea already in split1 v2: a bank piece of up to 3-4 nodes that meets the whole wish ends the branch): big 40 built 9 and 9 (1 WRONG, the control-char case); hidden 60 built 54 and 54, 0 WRONG (90%, from 76.7%), and 2.3x faster. Real gain on hidden, not on big.
8. A3 + A4 together: big 6, hidden 55 (0 WRONG). No gain on big.
9. Only 13 different big programs were built by ANY of 13 big-40 runs (3 of them built in all of them). The same easy ones every time.
10. Every WRONG is the same program (test_1-25), same control-character edge input "\u0000" (built writes b:"" where the hidden writes b:t). No other WRONG anywhere. Pass lines: Q1 PASS, Q2 FAIL, Q3 FAIL, Q4 FAIL, Q5 PASS, Q6 PASS, Q7 A3 has 0 WRONG; A4 has 1 WRONG (known edge) so A4 not "good" by the rule; Q8 FAIL on big.

## Tables (big 40 = 40 test programs size 26-40; same as scale1)
cant = can't reasons: time / no legal move / too deep / out of checks / other.
| arm | built | WRONG | can't by reason | mean ms |
|---|---|---|---|---|
| A0a baseline 20 s | 7 | 1 | 20 / 9 / 4 / 0 | 15,997 |
| A0b baseline re-run | 6 | 1 | 22 / 8 / 4 / 0 | 17,009 |
| A0c baseline + net cache only | 7 | 1 | 20 / 9 / 4 / 0 | 16,873 |
| A1a 100 s, 5x budget | 8 | 1 | 14 / 11 / 7 / 0 | 72,049 |
| A1b same, re-run | 8 | 1 | 16 / 10 / 6 / 0 | 116,468 |
| A2 oracle root idea | 7 | 1 | 17 / 11 / 3 / 1; other 1 | 13,237 |
| A2b oracle 2 levels | 3 | 0 | 11 / 20 / 3 / 0; "no way found" 3 | 9,072 |
| A2z oracle idea every node | 3 | 0 | 3 / 31 / 0 / 0; "no way found" 3 | 4,468 |
| A3a value score (cache on) | 8 | 0 | 11 / 4 / 0 / 17 | 13,124 |
| A3b re-run | 8 | 0 | 19 / 6 / 0 / 7 | 17,113 |
| A4a bankmatch | 9 | 1 | 19 / 8 / 4 / 0 | 16,059 |
| A4b re-run | 9 | 1 | 19 / 8 / 4 / 0 | 16,298 |
| A3+A4 | 6 | 0 | 24 / 4 / 1 / 5 | 16,895 |

## Tables (hidden 60, core1 every 3rd of 180)
| arm | built | WRONG | can't by reason (time / no move / other) | mean ms |
|---|---|---|---|---|
| A0a | 46 | 0 | 7 / 5 / 1 deep, 1 checks | 4,000 |
| A0b | 46 | 0 | 9 / 5 / 0 | 4,374 |
| A0c | 46 | 0 | 8 / 5 / 1 deep | 4,160 |
| A1a (100 s) | not measured | | | |
| A1b (100 s) | 47 | 0 | 7 / 5 / 1 deep | 21,433 |
| A2, A2b, A2z | not measured (oracle is measurement on big only) | | | |
| A3a | 49 | 0 | 8 / 2 / 1 checks | 4,584 |
| A3b | 49 | 0 | 9 / 2 / 0 | 4,719 |
| A4a | 54 | 0 | 1 / 5 / 0 | 1,686 |
| A4b | 54 | 0 | 1 / 5 / 0 | 1,854 |
| A3+A4 | 55 | 0 | 4 / 1 / 0 | 1,997 |
("A3 gets 3 more built on hidden" is small vs noise; A4's +8 is outside noise.)

## What blocks big programs (one paragraph)
Not time, not data, not the model, not the first moves. Even when told the true idea at every node, the generator cannot build the candidate children for list-shaped parts (list literals, map/filter with a source list, lcat of two unknown parts, lget): those pieces come from a hand-made bank of up to 3-4 nodes, and in big programs the needed pieces are bigger, so the node has "no legal move". When the first wrong or too-small choice is made, the depth-first search then wanders (depth up to 21, 400-1300 checks) until the time or checks run out. A value score that orders the search does not fix a missing candidate (A3 +1). A bank match that closes small branches early helps on mid programs (hidden +8) but not on big ones (+2). Next fix to try (PROPOSAL, not tested): learn to PROPOSE the pieces (list lengths and elements, map source list, lcat cut point, if-condition) instead of taking them from the hand bank.

## Pass lines (PASS_LINES.md, written before the final runs, unchanged)
Q1 PASS (7 and 6 built, 1 WRONG each: within 4-10, 0-1 WRONG). Q2 FAIL (A1 8 vs A0 6.5; needs +6). Q3 FAIL (A2 7, A2b 3 vs 2 x 6.5). Q4 FAIL (A3 8 and 8, needs 13+). Q5 PASS (A3 hid 49 vs 46). Q6 PASS (A3 4.6 s vs 4.2 s mean, ratio 1.1). Q7: A3 0 WRONG on both sets; A0/A1/A2/A4 have the 1 known control-char WRONG on big 40 so none of them is called good. Q8 FAIL on big (A4 9 vs needed 13); passes the no-harm side (hid 54, 0 WRONG), but 1 WRONG on big.

## Limits
Big 40: 1 program = 2.5 points, noise +-3. Two runs per arm only for A0, A1 (big only for A1a), A3, A4. Value score trained on 300 FRESH generated programs (sizes 12-40, seeds 30010-30013/30100-30103, never seen by the model, never test/hidden); first try of train programs from scale1 was dropped because W2D3 had trained on them (too easy, biased); 43,560 labelled sub-wish records, only 3.8% successes; val AUC 0.93 on held-out programs (depth-1 AUC 0.77). Value is linear on the model's pooled state. Only one A3 setting tried (no tuning on test). Oracle arms force the idea only (the true sibling pieces still come from the bank), and oracle at 2 levels / every node being worse than baseline is partly because idea forcing removes `let`/other fallbacks; so oracle numbers are a lower bound. Failure counts by idea come from one A2z run (events, not programs). Hidden 60 for A1a, and for oracle arms, not measured. CPU shared; 20 s wall caps.

## Files and re-run (toyworld/bigwish1/)
PASS_LINES.md, gen_v.ts (split1 gen + flags), run_v.ts (scale1 run + flags + train mode), gen.ts/run.ts (frozen copies for A0a), enc.ts, model.ts, a0.sh, chain.sh, train_value.py, data/value1.json, data/val_*.jsonl, data/gen/ (fresh train programs), summ.ts, results/ (*_summary-style .out files, jsonl per shard, old/).
Env flags: MS, BUDGET, ORACLE=1|2|99, VALUE=data/value1.json, CACHE=1, BANKMATCH=1, VBETA/VPRUNE/VNID/VPER, NOHID=1, LOGV=file.
Re-run: `export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules; sh a0.sh A0a 4` (baseline); `MS=100000 BUDGET=7500 sh a0.sh A1a 4`; `ORACLE=1 NOHID=1 sh a0.sh A2 2`; `VALUE=data/value1.json CACHE=1 sh a0.sh A3a 3`; `BANKMATCH=1 sh a0.sh A4 3`. Value training data: `LOGV=data/val_0.jsonl node run_v.ts train T1 0 4 400` (4 shards), then `python train_value.py data/value1.json data/val_*.jsonl`. Summary: `node summ.ts <tag>`. Fresh programs: `TOL=3 node ../data1/gen.ts data/gen/u_c0 30100 7000 26 40` (and u_b* sizes 12-25).

