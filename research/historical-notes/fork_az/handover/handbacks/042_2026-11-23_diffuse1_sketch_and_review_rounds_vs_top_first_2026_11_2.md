time: 2026-11-23T18:59:11.171Z
source: agent-ab69f6307a9aaa15f.jsonl
(helper output, saved verbatim; not owner text)

# diffuse1: sketch and review rounds vs top-first (2026-11-23)

## Summary
1. Built toyworld/diffuse1/: a whole-tree sketch with review rounds on the same picker (W2D3), bank, split rules and kernel checks as scale1. Same 20 s and 1500-check cap per build call, same outer counter-example loop, same judge.
2. Big-40 (sizes 26-40), two runs per arm: TOP 6 and 6 built (15.0%, 1 WRONG each). DIFF 9 and 9 built (22.5%, 0 WRONG). That is 1.5x, not the 2x line.
3. Hidden-60: TOP 46 built (76.7%, 0 WRONG). DIFF 50 built (83.3%, 0 WRONG). One run each.
4. Curve, built % at buckets 3-11 / 12-25 / 26-40 / 41-60: TOP 65.0 / 32.5 / 15.0 / 10.0. DIFF 72.5 / 40.0 / 22.5 / 7.5.
5. The curve is NOT flatter. Slope per bucket: TOP -18.3, DIFF -21.3. Built rate still falls steeply with size, and at 41-60 DIFF (3 of 40) is no better than TOP (4 of 40).
6. WRONG: TOP 3 (all runs), DIFF 2 of 116 built. All 5 are the known "\u0000" control-character edge (the old code is only asked about it by the judge).
7. Pass lines: PASS D2, D6, D7. FAIL D1 (1.5x, not 2x), D3, D4, D5 (DIFF 2 wrong of 116 built, the line allowed 1). The verdict rule needed D1, D2, D3, D5 and D6, so "diffusion is better" is NOT shown.
8. DIFF is about 1.5x TOP on 26-40, but only about 1.1x on small programs (72.5 vs 65.0). Its gain is largest at mid and big sizes, then disappears at 41-60.
9. Failures are mostly "out of time" (25-30 of 40 on big). A review round is not cheaper than a top-first search step.
10. The owner's goal (built rate that does not fall with size) is not met by this design.

## Design as built (what I changed or added)
- Files: diffuse.ts (Diff class), fastgen.ts (cache), run.ts (copy of scale1/run.ts with ARM=top|topc|diff), runset.sh, report.ts.
- Sketch: every node holds (spec = derived wish, a move or a HOLE). Draft takes the first move from the picker that passes its kernel check. There is no backtracking. A branch with no legal move becomes a hole and the draft carries on with its siblings. Drafts go down to full depth.
- Review: each finished subtree is run against its own spec (a failure marks the node BAD; this never fired, bad = 0 in every row I looked at). Blame of a node = sum of open-item costs below it, times 0.7 per level of distance. An open item is a hole or a bad node. Its cost is the picker's predicted size of its wish, times 1.5 if the hole had no legal move.
- Fix: pick a node by blame (60% the top one, 40% by sampling), divided by 1.5 powers of the number of tries there. Any depth, root included. Re-propose from the picker's top-k (k grows with tries), re-derive the children's specs, re-draft the subtree. Keep it only if the whole-sketch score improves by more than 0.5, else revert. A rejected move is never retried at that node.
- Changes from your brief, all mine:
  - Score = estimated final size (nodes placed plus predicted size of all open items), not open cost alone. Open cost alone rewarded endless add/sub chains.
  - Size budget per node: 2 x predicted size + 4. This stops those chains.
  - Stall kick: after 8 fix tries with no gain, force one re-proposal at a shallow node even if worse.
  - Restart: when every node is exhausted, start a new sketch from a different root move (population one after another, not parallel).
  - The network output is cached per wish (fastgen.ts). To separate the cache from the search order I also ran TOPC (top-first plus the same cache).
- Not built: a learned "where to fix" score. Blame comes only from the size head.
- Tuning used separate sets only: data1 test programs not in big-40 ("dev"), and a separate fresh 12-25 set (seed 31502). The final sets were not used for tuning. The design was frozen before run_final.sh.

## Tables
Same caps for every arm: MS 20000, BUDGET 1500. Can't reasons are as written by the runs.

| run | n | built | WRONG | can't by reason | ms mean | checks mean |
|---|---|---|---|---|---|---|
| TOP big-40 run1 | 40 | 6 (15.0%) | 1 | no legal move 8, out of time 22, too deep 4 | 17565 | 347 |
| TOP big-40 run2 | 40 | 6 (15.0%) | 1 | same counts | 17114 | 412 |
| TOPC big-40 (1 run) | 40 | 7 (17.5%) | 1 | no legal move 9, out of time 20, too deep 4 | 16832 | 738 |
| DIFF big-40 run1 | 40 | 9 (22.5%) | 0 | out of time 25, out of checks 3, no legal move 3 | 16449 | 686 |
| DIFF big-40 run2 | 40 | 9 (22.5%) | 0 | out of time 26, out of checks 2, no legal move 3 | 16610 | 731 |
| TOP hidden-60 | 60 | 46 (76.7%) | 0 | out of time 9, no legal move 5 | 4559 | 111 |
| DIFF hidden-60 | 60 | 50 (83.3%) | 0 | out of time 8, no legal move 2 | 4337 | 124 |

Per size bucket (fresh programs, seeds 31000+; 26-40 = the big-40):

| arm | bucket | n | built | WRONG | can't by reason | ms |
|---|---|---|---|---|---|---|
| TOP | 3-11 | 40 | 26 (65.0%) | 0 | no legal move 2, out of time 12 | 6693 |
| DIFF | 3-11 | 40 | 29 (72.5%) | 0 | no legal move 3, out of time 8 | 6306 |
| TOP | 12-25 | 40 | 13 (32.5%) | 0 | too deep 1, no legal move 8, out of time 16, no way found 2 | 11413 |
| DIFF | 12-25 | 40 | 16 (40.0%) | 1 | no legal move 9, out of time 14, out of checks 1 | 9511 |
| TOP | 26-40 | 2x40 | 15.0% | 1 per run | see above | 17340 |
| DIFF | 26-40 | 2x40 | 22.5% | 0 | see above | 16530 |
| TOP | 41-60 | 40 | 4 (10.0%) | 1 | out of time 25, no legal move 7, too deep 3, no way found 1 | 18034 |
| DIFF | 41-60 | 40 | 3 (7.5%) | 1 | out of time 30, out of checks 2, no legal move 5 | 17880 |

- Noise: TOP run 1 and run 2 gave the same count, so the 2 runs show no spread. Scale1 saw 7 vs 10 on a similar setup, so treat +-3 programs as the noise.
- The cache alone (TOPC) gives about +1 program (7 vs 6, one run). The DIFF gain is therefore mostly not the cache. 7 vs 9 is inside the noise, so I do not claim DIFF beats TOPC.
- Fresh 41-60: only 74 programs were generated (sizes 41-60, mean about 48). Built programs there are 3 and 4, so no conclusion is possible between the arms at that size.
- Rare hang: one DIFF tuning run (a 12-25 program) took 612 s in one call. I could not reproduce it (4 retries). A 3 s slow-call logger is in diffuse.ts; results/slow.log stayed empty in the final runs, and no final run exceeded the cap by much. Not found: its cause.

## 3 examples of a sketch improving (DIFF big-40 run 1, all built right)
Each line is a round. S = estimated final size; open = predicted size of the open items. `?!` = hole with no legal move.

Example A, test_6-18 (size 33, 707 ms):
- r0 draft S=53.4: `lcat(lcat([if(lt(s," "),{a:2,b:""},?!)], lcat(lcat([{a:1,b:s}],[{a:slen(s),b:s},{a:3,b:s}]),[{a:0.5,b:s}])), [{a:1,b:s}, if(lt(s," "),{a:2,b:""},?!)])`
- r1 fix at depth 3, if to rec: S=42.2. One hole is gone.
- r2 fix at depth 1, list to lcat (a HIGH node): S=33.0, no holes. Final tree: `lcat(lcat([{a:2,b:s}], lcat(lcat([{a:1,b:s}],[{a:slen(s),b:s},{a:3,b:s}]),[{a:0.5,b:s}])), lcat([{a:1,b:s}],[{a:2,b:s}]))`

Example B, test_13-25 (size 27, 4.6 s):
- r0 draft S=51.7: a deep `floor(neg(mul(...?)))` chain with a hole at the bottom.
- r1, r2: two deep fixes (depth 12, 10) that only make the chain shorter (S 50.0, 49.5).
- r3 fix at depth 1, lcat to list, forced by the stall kick: S=30.0, no holes. Final tree: `lcat(if(lt(x,y), lcat(map([""],e2=>cat(sat("a",y),"-")), map([" "],e2=>sat("a",y))), []), [sat(" ",y), "-", slice("-",y,x)])`

Example C, test_1-8 (size 26, 4.3 s):
- r0 draft S=81.0, open 37.
- r1 to r4: four fixes at depths 4-5 (lget to slice, lcat to lcat (kick), lget to fold, lget to llen), S 80.3, 80.3, 64.4, 53.6.
- r5 fix at the ROOT (depth 0), lcat to lcat (a new split point): S=24.0, no holes. Final tree: `lcat(lcat(lcat([cat(sat(s,2),s), fold(l,s,(acc2,el2)=>sat(s,el2))], map(l,e2=>sat(s,e2))), [s]), [s])`
- In all 3 the last, successful step is a fix of a high node (depth 0-1) that deep fixes alone did not find.

Full histories are in each row's `diff.hist` in results/dif1_test_*.jsonl. D7 count: 23 programs of the big-40 ended with a smaller score than the first draft and had a high accepted fix (the line was 5).
- Mean per big-40 program: 73.6 fix tries, 14.2 accepted.

## Every WRONG, with an example
All 5 are a loss at the "\u0000" input, which no question used. (core1_fix2 Q4/Q5 questions were not used here, same as scale1.)
- TOP test_1-25 (size 39): built `lcat(lcat([{a: sub(2, floor(...)))...` where the hidden program has `{a:3,b:"\u0000"}`. It fails at input ["\u0000","\u0000"] with the first list element different. Same program in top1, top2 and topc1.
- TOP freshh f_h2-3 (size 51): at ["\u0000","\u0000"] the list element `{a:0.5,b:"\u0000"}` is wrong. DIFF built the same wrong program on the same hidden program, so both arms err the same way.
- DIFF freshm f_m-41 (size 18): hidden `if(not(le(s," ")), {a:0.5,b:s}, {a:floor(sindex(s," ")), b:cat("-",cat("-",s))})`. Built `{a:if(lt(s," "),-1,mul(neg(floor(...)))...)}`. At s="\u0000 " it gives a=-1, wanted 1.

## Pass lines result (written first, unchanged)
- D1 FAIL. DIFF big-40 built mean 9.0 vs TOP 6.0, needed 2x (12). DIFF had 0 WRONG.
- D2 PASS. Hidden-60: DIFF 83.3% vs TOP 76.7%, wrong 0.
- D3 FAIL. Slope DIFF -21.25 vs TOP -18.25 points per bucket. Needed flatter by 25%.
- D4 FAIL. DIFF built at 26-40 is 22.5%, which is 31% of its 3-11 rate (72.5%). Needed 60%.
- D5 FAIL. DIFF 2 wrong of 116 built. The line was at most 1 per 60 built, and I wrote it as at most 1 here. TOP had 3 wrong of 101 built.
- D6 PASS. DIFF mean 16530 ms vs TOP 17340 ms on big-40.
- D7 PASS. 23 programs (needed 5).
- Verdict by the fixed rule: diffusion is NOT shown to be better (D1, D3, D5 fail).

## What to try next (proposals, not tested)
1. The wins are small. Most big-program failures are probably missing pieces (hand bank of at most 3-4 nodes, `if` conditions, lcat split points), not the search order. Splitting those out first with a longer per-node time and bigger bank is the cheaper test. A bank-match (BANKMATCH=1) on both arms would show it.
2. Sketch score: predicted size from the picker is weak (error about 6.6 nodes on big nodes). A learned "where to fix" score trained only on TRAIN programs should be tried, as in your optional point.
3. Real parallel sketches (population) running at the same time instead of one after the other. This would also use the time that is lost to the 20 s cap.
4. Run DIFF twice with different random seeds. I used `Math.random` for the pick, so runs are not reproducible. TOP is deterministic, so it showed no spread.
5. Equal budget on fresh bigger programs (41-60) was too few built programs to say anything. Use more programs or a longer cap.

## Limits
- n=40 per bucket per run; one program = 2.5 points. Fresh 41-60 had only 74 programs, 40 used.
- TOP re-ran identically twice, so the noise for TOP is not measured. DIFF noise is measured only by 2 runs with the same count (9 and 9).
- Hidden-60, fresh 3-11 / 12-25 / 41-60, and TOPC were run once per arm.
- Hang of 612 s in a tuning run not explained. The other 2 CPU-heavy processes of other helpers shared the PC.
- The tuning runs gave single-run results on 24 programs only: dev (the 24 data1 test programs not in big-40): TOP 0, DIFF 2 / 1 / 3 across versions. 12-25 tuning set: TOPC 11, DIFF 10-11.
- The picker's randomness (`Math.random` in pick/kick) was not seeded.
- DIFF still uses the hand parts of split1 (bank, cut points, `if` rows). It only changes the search order, so capability gaps are unchanged.
- This was done in one session, within about 3 h, on the same W2D3 model; a different model or features could change the result.

## Files and re-run (C:\Users\ilver\Desktop\AI\toyworld\diffuse1\)
- PASS_LINES.md, diffuse.ts, fastgen.ts, run.ts, runset.sh, run_final.sh, gen_fresh.sh, summ.ts, report.ts, fresh/ (fresh programs), results/ (all jsonl and logs, summary_all.txt), prof/ (one profile; forward pass was 66% of time).
- Re-run: `export NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules; sh gen_fresh.sh` (once), then `sh run_final.sh` (about 90 min wall, 2 processes), then `node report.ts` (tables, curve, pass lines, WRONG list).
- One run: `sh runset.sh <top|topc|diff> <tag> <test|hid|freshm|freshs|freshh> 2 <n>`. Use lowercase unique tags (file names are case-insensitive on this PC).
- All my processes finished. Nothing left running. toyworld/bigwish1 and other folders were not touched.
- I did not write REPORT.md. The main session should save this text as toyworld/diffuse1/REPORT.md.
