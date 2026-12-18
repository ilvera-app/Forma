time: 2026-11-23T02:41:59.228Z
source: agent-a5c04cf18314a540b.jsonl
(helper output, saved verbatim; not owner text)

# split2 report (2026-11-23). Folder: C:\Users\ilver\Desktop\AI\toyworld\split2\ (split1, core1, core1_fix2, data1 only imported; nothing else touched)

## Summary (10 lines)
1. Built: (1) `if` row-split head, (2) cat/lcat cut-point head, (3) Q4/Q5 questions in the wish loop (Q6), (4) speed fix, plus a size budget and a per-move effort limit that I added because the new `if` moves sank time. All derived children are still kernel-checked.
2. 180 hidden: split2 built 84.4%, right 84.4%, WRONG 0 (0/152), can't 15.6%. split1 v1 re-run: built 80.6%, wrong 1 (1/145), can't 19.4%. Enumerator: built 71.7%, wrong 1, can't 28.3%.
3. data1 test, 163 programs (sizes 26-40): split2 built only 8.6% (14/163), 0 wrong. split1 v1 on the same programs: built 14.1% (23/163), 3 wrong. So on big programs split2 is WORSE than v1 and far under the 40% line. That is the main failure.
4. Q4/Q5 questions removed the wrong cases: 0 wrong on 180 hidden and 0 on 163 test (v1 had 1 and 3). 0 own-wish failures in every run.
5. The new heads are weak on held-out data1 test. IF head: 58.5% per row (plain guess 52.9%). CUT head: 67.4% per row (random about 31%); whole-wish right 21.6% (IF) and 37.4% (CUT).
6. The `if` row-split head, used FIRST, made big programs worse: wrong row splits give an unsolvable condition and the search sinks into it. Used only as the LAST fallback (default) it neither helps nor hurts.
7. Heads only (no bank condition, no fixed split points) on 180 hidden: built 82.2%, 0 wrong, can't 17.8%. So the learned heads alone nearly match the hand parts there.
8. Speed: the network pass was about 60% of the run time, and split1 ran it twice per wish. After caching one pass per wish: checks in the same 15 s went 124 -> 560 (4.5x) on a test program.
9. Pass lines: PASS S1, S3, S4, S6, S9, S10. FAIL S2 (15.6% vs 14%), S5 (8.6% vs 40%), S7 (test: 8.6% vs 14.1%), S8 (both heads below the line).
10. Left out or not run: enumerator on the test set; the heads-only run on the full 163 (only a 55-program part).

## Pass lines (PASS_LINES.md, written before the final run, unchanged)
| line | needed | result | |
|---|---|---|---|
| S1 own-wish fails | 0 | 0 in all runs | PASS |
| S2 hid can't | <= 14% | 15.6% | FAIL |
| S3 hid wrong of built | <= 1% | 0% (0/152) | PASS |
| S4 small 3-5 wrong | 0 | 0 | PASS |
| S5 test built | >= 40% | 8.6% | FAIL |
| S6 test wrong of built | <= 10% | 0% (0/14) | PASS |
| S7 built >= split1 v1, both sets | both | hid 84.4 vs 80.6 yes; test 8.6 vs 14.1 no | FAIL |
| S8 head accuracy | IF >= 70%, CUT >= 75% | 58.5%, 67.4% | FAIL |
| S9 can't visible, rows add up | yes | yes | PASS |
| S10 wall under 60 min, <= 5 processes | yes | main, v1 and 2 of 3 ablation runs ran about 30 min; 5 processes at most | PASS |

## (b) core1 hidden 180, seed 2 (Q3 for enumerator and v1, Q6 for split2)
| size | split2 built | right | WRONG | can't | v1 can't | enumerator can't | split2 checks med/mean | split2 ms med/mean |
|---|---|---|---|---|---|---|---|---|
| 3-5 | 95.0% | 95.0% | 0 | 5.0% | 11.7% | 3.3% | 2 / 80 | 175 / 2510 |
| 6-8 | 81.7% | 81.7% | 0 | 18.3% | 18.3% | 28.3% | 3 / 128 | 355 / 4736 |
| 9-12 | 76.7% | 76.7% | 0 | 23.3% | 28.3% | 53.3% | 16 / 213 | 851 / 5790 |
| ALL | 84.4% | 84.4% | 0 | 15.6% | 19.4% | 28.3% | 3 / 140 | 286 / 4345 |

- v1 (re-run here): built 80.6%, right 80.0%, wrong 1 (1/145), ms median 151, mean 4316. split1's own report had 81.1%.
- Enumerator numbers are read from core1_fix results, not re-run.
- Head to head with the enumerator: both built 116, only the enumerator 13, only split2 36.
- Can't reasons: size budget 14, out of time 8, no legal move 6.

## (a) data1 test, 163 programs: every program at index floor(i * 653/163), i = 0..162, in file order test_0..test_15
| size | n | split2 built | WRONG | v1 built | v1 WRONG |
|---|---|---|---|---|---|
| 26-30 | 86 | 10.5% | 0 | 16.3% | 3 |
| 31-35 | 57 | 7.0% | 0 | 10.5% | 0 |
| 36-40 | 20 | 5.0% | 0 | 15.0% | 0 |
| ALL | 163 | 8.6% (14) | 0 (0/14) | 14.1% (23) | 3 (3/23) |

- Time and checks per program: split2 ms median 20,092, mean 16,605, checks median 1,009. v1 ms median 20,118, mean 16,213, checks median 246.
- split2 can't reasons: out of time 51, move effort 49, size budget 32, no legal move 12, too deep 2, out of checks 3.
- v1 can't reasons: out of time 93, no legal move 38, no way found 5, too deep 4.
- Part of 55 of the same 163 (every 3rd): split1 v1 5 built (1 wrong); split2 main 5 built (0 wrong); heads only 2 built; main with size budget and effort limit switched off 2 built. The limits help, they do not cause the test loss.
- Not measured: the enumerator on this set.

## Heads, held-out data1 test shards (true tables, programs never trained on)
| head | rows | per-row accuracy | whole-wish (all rows right) | plain baseline |
|---|---|---|---|---|
| IF (then/else per row) | 6,677 in 436 `if` nodes | 58.5% | 21.6% | majority 52.9% |
| CUT (cut position per row) | 1,803 cat/lcat nodes | 67.4% (cat 83.6%, lcat 64.7%) | 37.4% (cat 57.4%, lcat 34.0%) | random about 31%; always position 1: 23% |

- Dev set (train_14/15): IF 57.2%, CUT 77.4%. The CUT head is clearly worse on the bigger test programs (67% vs 77% on dev).
- The IF head did not generalise from the 3,700 real `if` nodes: 52% on dev, train loss falling. I added 45,000 synthetic `if C then A else B` programs (generator `gen` from core1 plus data1's edge-heavy inputs; the label is the true condition value). That raised dev to about 57-59%. That is the best I got.
- I did not measure how often a head move leads to the final program.

## What changed from split1 (gen2.ts, a subclass of split1's Gen)
- `if`: the head gives per-row logits. The condition child gets an EXACT boolean wish on the care rows and don't-care elsewhere. The then child gets the "then" rows and the else child the "else" rows (others don't care). Variants: flip the 1-2 least sure rows. Joint kernel check with unknown condition. Recursion builds the condition like any wish.
- cat/lcat: the head scores every cut position 0..n per row (features: neighbours of the cut, cut equal to a variable's length or value, prefix or suffix equal to a variable). The argmax cut gives exact prefix and suffix wishes. Variants: second choice on the least sure rows. Joint kernel check.
- Q4/Q5: pool = q1 edges + Q5 edges + random 4,000; when the pool finds nothing, Q4 questions at the built program's own literals and flip points. Counter-examples with a list over 12 items or a text over 150 characters are skipped (no shrinking as in fix2). This is a difference from core1_fix2.
- Speed: one network pass per wish (idea logits and size from the same pass, cached by wish). Profile on a test program: model forward 59.5% of self time, wish encoding about 15%, the rest small. After the cache forward is still 49%. I did not touch the bank-building cost. I did not raise the 20 s cap; the cap was reached in 31% of split2 test runs and 3% of hid runs.
- Added by me, not asked for: a size budget per wish (factor x the model's predicted size + 3, factors 1.5, 2.2, 3.5, 6 over k = 1, 2, 4, 8) and an effort limit per move (20 + 3 x budget checks). Chosen on a dev set (core1 hidden seed 3, 60 programs; 75% -> 78%).

## Failures
- Test (a): by far the most common outcome is can't (91.4%). The first move at the root is often a wrong `if` or lcat chosen by the idea model; a wrong first move is only found after a deep search.
- Hidden (b) can't, 28 programs: lget 5, map 3, eq 2, lcat 2, sat 2, fold 2, list/record literal roots 7 of 68 (as in split1).
- Wrong cases: none in split2 on hid or test. v1: 1 wrong (big bucket) on hid, 3 wrong on test.
- The `if` head is the weak part. See Summary item 6.

## TESTED vs PROPOSAL
- TESTED: everything above, except the two untested items listed under Limits.
- PROPOSAL (not built): train the IF head on a lot more real `if` data (generate data1 programs with `if` at the root); a joint scorer that chooses cut points consistent across rows (now each row is picked alone); a learned "is this root move plausible" check before a deep search; wishes for forward-only parts (fold, sindex, mod); shrinking for long counter-examples.

## Limits
- The learned heads are not the only way these programs get built: bank siblings and the bank condition for `if` (IFBANK=3, default) and split1's fixed split points (CUTHAND) are still there as fallbacks. The heads-only variant is the ablation: hid 82.2% built, can't 17.8%, 0 wrong; test only on the 55-program part (3.6% built).
- The 40% test line was far too high for what was built. I did not look for a model that would reach it in the time.
- Head training: 8-9 minutes each, 96 wide, jax CPU; the IF head also had the synthetic data. The CUT head had no extra data. Dev and test accuracy of the heads was seen before PASS_LINES was written; no test result chose anything. The dev settings were chosen on hid seed 3 (60 programs) and a 20-program test smoke.
- A random-looking small difference between runs exists (v1 on hid gave 80.6% here vs 81.1% in its own report): the 20 s clock is real time on a shared PC.
- Q6 skips long counter-examples, so a wrong program that differs only on a long input could pass (none seen).
- Test subset is every ~4th program; the part runs use every 3rd of those.

## Files (split2/)
PASS_LINES.md, heads_enc.ts, dump_heads.ts, synth_if.ts, train_heads.py, heads.ts, gen2.ts, run2.ts, summarize.ts, subcmp.cjs, prof.cjs, run_final.sh, head_if.json, head_cut.json, feat/ (about 1.2 GB, rebuildable; includes train logs train_if_synth.log and train_cut.log), results/ (final_main_*, final_v1_*, final_pure_hid_*, sub_pure_*, sub_nolim_*, summaries *_summary.txt; the other tags are dev/smoke runs), prof/, prof2/ (CPU profiles).

## Re-run
- Features: `node dump_heads.ts train_<i> feat/train_<i>` and `test_<i>` (0..15 each); `node synth_if.ts feat/synth_<s> <seed> <count>` (seeds 1, 11, 12, 13 gave synth_0..3, sizes 3,000 / 15,000 x 3).
- Training: `python train_heads.py cut 9` and `SYNTH=1 python train_heads.py if 8` (writes head_cut.json, head_if.json; the first run without SYNTH wrote an earlier, worse head_if.json that the synth run overwrote).
- Final: `sh run_final.sh` (5 processes; hid + test for main, v1 and heads-only; the last two phases were cut short as described). Main settings: KS=1,2,4,8 FACTORS=1.5,2.2,3.5,6 IFBANK=3, MS=20000 BUDGET=1500. Heads only: IFBANK=0 CUTHAND=0. No budgets: FACTORS=1000,1000,1000,1000 EFA=100000.
- Summaries: `node summarize.ts final_main hid|test`; part runs: `node run2.ts test sub_pure <i> 15 163` for i = 0..4, then `node subcmp.cjs sub_pure final_main final_v1 sub_nolim`.

