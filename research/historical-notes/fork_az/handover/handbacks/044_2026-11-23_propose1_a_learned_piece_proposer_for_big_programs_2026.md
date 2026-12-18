time: 2026-11-23T20:05:20.449Z
source: agent-a5c2beaee872f0b11.jsonl
(helper output, saved verbatim; not owner text)

# propose1: a learned piece proposer for big programs (2026-11-23, CPU, model scale1 W2D3)

## Summary
1. I built a learned piece proposer for TWO slots: the cut point of lcat/cat, and the source list of map. Other slots (list literal, lget, filter source, fold, mod, sindex, sibling pieces of add/cat/if...) still use the hand bank in every arm.
2. The proposed pieces are good in isolation. On held-out test programs (16 shards, size 26-40), 1526 real cuts: the true cut is among the proposals 93.5%, top-1 66.5%, top-3 87.4%. The hand cuts reach only 52.3%.
3. Map sources: of 703 map nodes, the hand bank has the true source table for 420 (60%); the learned proposer has it for 249 (35%), including sources of 24-28 nodes that no hand bank can make.
4. But whole programs do NOT rise. Normal builder, big 40 (two runs): hand 7 and 6 built, learned 5 and 5, both 8 and 9. That is noise (+-3), not 2x.
5. Oracle (true idea forced), strict (the 31 of bigwish1): "no legal move" hand 30/32, learned 26/25, both 24/24. Target was <= 10. FAIL.
6. Oracle where the idea is forced only while the child wish is still the true table (new, called ORACLE=98): "no legal move" hand 14/14, learned 10/11, both 8/8. Built 5/5, 6/6, 6/6.
7. Hidden 60: hand 46, learned 45, both 47. 0 WRONG. Cost the same (ms 3869 / 3718 / 4802).
8. Learned-only is WORSE on mid-size programs (train programs size 12-25: hand 12 of 21, learned 7 of 21). Dropping the hand sibling forms loses more than the learned cuts add. "both" is the safe choice.
9. Pass lines: P1 FAIL (strict oracle), P2 FAIL, P3 PASS (only the known control-character WRONG), P4 PASS, P5 PASS, P6 PASS, P7 n/a. The main goal (2x built on big programs) FAILS.
10. Why no gain: the missing piece is one block among several. The learned arm turns "out of time" into "too deep" (4 -> 11): the depth-first search still wanders. The other slots are still hand-made. This test does not show that learned pieces are useless; it shows that these two slots are not the bottleneck by themselves.

## Design
- Where: toyworld/propose1/gen_p.ts (copy of bigwish1/gen_v.ts, edited). Flag PROP = none (hand bank) | learned | both. Everything else (split rules, joint checks, final check, WRONG counting) is unchanged. Proposals are untrusted.
- Slot 1, lcat/cat cut (piece.ts). A cut = how long the left part is, per row. The candidate cuts come from a family: constant from front, constant from back, "length of a number piece of the context" + offset (llen(l), slen(s), vars; offset -2..2), 2x and 3x of it, sum of two lengths, halves. Both parts then become ordinary sub-wishes (so pieces can be any size). A small MLP (42 features -> 32 -> 1, softmax over the candidates of one node) ranks them. Features: kind, constant, which number piece, row/length stats, whether left/right table already is a bank piece, element type. Move order: predicted size of children plus 2 x (-log learned prob). Top 6 cuts per node.
- Slot 2, map source (piece2.ts). out = map(S, body). Take a small body from the bank of bodies (up to 3 nodes), turn the wished output back through the body with the core1 rule (one level at a time), get the TABLE of S per row, verify forward. S is a sub-wish of any size. A small MLP (24 features) ranks (body, S table) candidates.
- Training data: TRAIN programs only: data1 train shards (sizes 3-25) + scale1 new shards (bigwish1/data/gen u_*). Cut scorer: 16,098 lcat/cat nodes (10.5k with a true cut in the family after the first dump; final dump see data/cut*.jsonl). Map scorer: 7,366 map nodes. Never the test 40, hidden 60 or the fresh 41-60.
- Scorer quality: cut scorer on held-out train nodes: top-1 81%, top-3 98% (random 53%). Map scorer: top-1 99% but random guess is already 96% (usually 1-3 candidates), so the map scorer carries little signal. Honest label: the cut FAMILY and the body bank are hand-made; only the ranking is learned.
- New oracle ORACLE=98: forced idea only while the child wish equals the true sub-table (the strict one gives a wrong child idea after any different but valid cut, which causes false "no legal move").

## Tables (big 40 = data1 test size 26-40; two runs a/b)
Oracle (measurement only), built / right / WRONG, "no legal move":
| arm | strict ORACLE=99 a | b | ORACLE=98 a | b |
|---|---|---|---|---|
| hand | 3/3/0, 30 | 3/3/0, 32 | 5/4/1, 14 | 5/4/1, 14 |
| learned | 2/2/0, 26 | 2/2/0, 25 | 6/6/0, 10 | 6/6/0, 11 |
| both | 4/4/0, 24 | 4/4/0, 24 | 6/5/1, 8 | 6/5/1, 8 |
(bigwish1 strict figure: 3 built, 31 no legal move.)

Normal builder, big 40:
| arm | run a built/right/WRONG | run b | no legal move / out of time / too deep (a,b) | mean ms |
|---|---|---|---|---|
| hand | 7/6/1 | 6/5/1 | 8,9 / 21,21 / 4,4 | 17.0k, 16.6k |
| learned | 5/5/0 | 5/5/0 | 11,10 / 12,13 / 11,11 | 10.8k, 11.2k |
| both | 8/7/1 | 9/8/1 | 6,7 / 25,24 / 1,0 | 16.8k, 17.1k |

Hidden 60 (one run each, 0 WRONG): hand 46 (ms 3869), learned 45 (3718), both 47 (4802).

Built (right) per size bucket:
| bucket | hand | learned | both |
|---|---|---|---|
| 3-11 (hidden, of 55) | 43 | 42 | 44 |
| 12-25 (hidden, of 5) | 3 | 3 | 3 |
| 26-40 (big 40, mean of 2 runs) | 5.5 | 5 | 7.5 |
| 41-60 (fresh 40, one run) | 2 | 3 | 4 |
| 12-25 (40 train programs, tuning only) | 12 of 21 | 7 of 21 | not run |
| 26-40 (same train 40) | 4 of 19 | 4 of 19 | not run |
Train 40 totals: hand 16 built, learned 12 (PBETA 0, 2, 6 gave 12 each: the learned-weight setting makes no difference).
Fresh 41-60 programs: made with data1/gen.ts (57 made, first 40 used, never trained on).

Proposer quality on test shards (examples.ts, 16 shards): cuts 1526 real (277 no-progress cuts skipped); in list 1427; top-1 1015; top-3 1334; hand cuts hit 798. Map: 703 nodes, 149 identity, hand source table 420, learned candidates 249, top-1 244.

## Examples of proposed pieces
Good:
1. lcat(map(l, ..), map(l, ..)) (size 11): proposed cut "pre llen(l)" = the true cut.
2. map(lcat(if(eq(floor(llen(l)),2), ...), ...), body) (size 32, source 28 nodes): proposed body {a: 0.5, b: e0} gives the true source table. The source (28 nodes) then goes to the search as a sub-wish.
3. map([add(add(y,y),y), neg(mul(y,x))], e0 => {a: e0, b: " "}) (size 14): body {a: e0, b: " "} gives the true source table (10 nodes).
Bad:
1. lcat(if(eq(floor(llen(l)),2), map(lcat(l,l),..), filter(..)), l..) (size 28): top-1 "pre 2*llen(l)" wrong; true cuts 0,0,4,1,1,4 (they depend on an if); true cut at rank 6.
2. lcat(lcat(["", sat("a",x)], [" ", sat("a",x)]), ...) (size 28): top-1 "pre 2" wrong; true cut is 4 in every row; rank 4.
3. map(lcat(filter(l, e0 => lt(-1, e0)), l), e0 => add(e0, 1)) (size 11): top-1 body neg(e0) gives a different source table, and the true source table is never proposed (filter inside the source).

## Every WRONG
All WRONG in the final arms are the known control-character case:
- test_1-25 (size 39), input ["\u0000","\u0000"]: wants records {a:3,b:"\u0000"}.. , the built program writes b:"" instead of b:t. It occurs in hand (N_none_a, N_none_b), both (N_both_a, N_both_b) and in the oracle ORACLE=98 hand/both runs (4 more). The learned-only arm never built this program, so it shows 0 WRONG.
- Train-set tuning runs only: u_b3-89 (size 12), input "\u0000": wants "\u0000", got "\u0000\u0000" (same control-character family; 3 tuning runs).
- Dev run (not a final arm): test_6-18 (size 33), input ["\u0000"], same family.
No other WRONG anywhere. Hidden 60, fresh 41-60: 0 WRONG.

## Pass lines (PASS_LINES.md, written before the final runs, unchanged)
- P1 oracle "no legal move" <= 10: strict ORACLE=99 (the 31 oracle): FAIL (24-26 remain). ORACLE=98: learned 10.5 (misses by 0.5), both 8 (meets the number) but the hand baseline there is 14, not 31, so the drop is 6 programs, not 21. I call P1 FAIL.
- P2 normal big-40 built >= 2x hand (6.5): learned 5, both 8.5. FAIL.
- P3 0 WRONG except control-char: PASS.
- P4 hidden 60 not lower than hand by > 3: learned -1, both +1. PASS.
- P5 cost <= 1.5x: learned 0.96x, both 1.24x. PASS.
- P6 no bucket worse by > 3 programs: PASS on test/hidden/fresh buckets (learned-only is worse on the train mid-size check, not a pass-line set).
- P7: P2 not met in any run. n/a.
Overall: FAIL on the main aim.

## Limits
- 40 big programs, noise +-3. 1 run per arm on hidden 60 and fresh 41-60. Fresh set is only 40 programs.
- Only two slots are learned; the rest is the hand bank in every arm (also in "learned"). Cut family, body bank and ranking inputs are hand-made; the learned part is the ranking and the choice. The map scorer is almost no signal.
- The learned arm still uses the hand bank for list literal (n <= 6), lget, filter source, fold, mod, sindex and binary-op siblings. The oracle numbers are lower bounds for that reason.
- ORACLE=98 was added during the work (the strict oracle makes false failures when a different but valid cut is chosen). Pass line P1 names both.
- Search is still depth-first; no change to that.
- Tuning of PBETA was done on train programs only and changed nothing.

## Files and re-run (toyworld/propose1/)
PASS_LINES.md, gen_p.ts (builder, flags PROP=none|learned|both, PM, PBETA, ORACLE=98|99, DIAG), run_p.ts (sets test|hid|fresh|train), piece.ts (cut family + scorer), piece2.ts (map source), dump_cut.ts, dump_map.ts, train_cut.py, train_gen.py, data/ (cut*.jsonl, map*.jsonl, cut_scorer.json, map_scorer.json, fresh_0.prog.jsonl), examples.ts, summ_p.ts, arm.sh, chain_or.sh, chain_n1.sh, chain_n2.sh, chain_tune.sh, collect.sh, results/ (all arms, results/examples16.txt).
Re-run: `PROP=both sh arm.sh N_both_a 2` (big 40 then hidden 60); `NOHID=1 ORACLE=98 PROP=learned sh arm.sh OC_x 2`; `SETN=fresh NOHID=1 PROP=both sh arm.sh F_both 2`; `sh collect.sh <tag>...`. Retrain: `node dump_cut.ts data/cutA.jsonl <train rec files>`; `python train_gen.py data/cutA.jsonl,data/cutB.jsonl data/cut_scorer.json` (same for map with dump_map.ts, shard base names). Needs NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules. All my processes are finished (none left running).

