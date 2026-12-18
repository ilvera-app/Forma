# split2: learned if row-split and cut-point heads (2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. Built: `if` row-split head, cat/lcat cut-point head, Q4/Q5 questions (Q6), speed fix, plus a size budget and per-move effort limit. All derived children kernel-checked.
2. 180 hidden: built 84.4%, right 84.4%, WRONG 0 (0/152), can't 15.6%. split1 v1 re-run: built 80.6%, wrong 1, can't 19.4%. Enumerator: built 71.7%, can't 28.3%.
3. data1 test, 163 programs (sizes 26-40): built only 8.6% (14/163), 0 wrong; split1 v1 on the same 14.1% (3 wrong). WORSE than v1 on big programs, far under the 40% line: the main failure.
4. Q4/Q5 removed the wrong cases: 0 wrong on 180 and on 163 (v1 1 and 3). 0 own-wish failures.
5. New heads weak on held-out data: IF 58.5% per row (majority baseline 52.9%); CUT 67.4% per row (random about 31%); whole-wish right 21.6% (IF), 37.4% (CUT).
6. IF head used FIRST made big programs worse (wrong row split -> unsolvable condition -> deep search); as LAST fallback (default) neutral.
7. Heads only (no hand bank condition, no fixed split points) on 180: built 82.2%, 0 wrong: the learned heads nearly replace the hand parts there.
8. Speed: network pass about 60% of run time and ran twice per wish; cached: checks in 15 s 124 -> 560 (4.5x).
9. Pass lines: PASS S1, S3, S4, S6, S9, S10; FAIL S2 (15.6% vs 14%), S5 (8.6% vs 40%), S7 (test worse than v1), S8 (heads below line).
10. Not run: enumerator on the test set; heads-only on the full 163 (only 55).

## (b) 180 hidden
| size | split2 built | WRONG | can't | v1 can't | enumerator can't |
|---|---|---|---|---|---|
| 3-5 | 95.0% | 0 | 5.0% | 11.7% | 3.3% |
| 6-8 | 81.7% | 0 | 18.3% | 18.3% | 28.3% |
| 9-12 | 76.7% | 0 | 23.3% | 28.3% | 53.3% |
| ALL | 84.4% | 0 | 15.6% | 19.4% | 28.3% |
Head to head with the enumerator: both 116, only enumerator 13, only split2 36. Can't: size budget 14, time 8, no legal move 6.

## (a) data1 test, 163 programs (index floor(i * 653/163))
26-30: 10.5% (v1 16.3%); 31-35: 7.0% (10.5%); 36-40: 5.0% (15.0%); ALL 8.6% (14.1%). Can't reasons: time 51, move effort 49, size budget 32, no legal move 12. 91.4% of outcomes are can't: the first move at the root is often a wrong `if` or lcat, only found after a deep search.

## Heads on held-out data
IF: 6,677 rows in 436 if nodes, 58.5% per row, 21.6% whole-wish (dev 57.2%; did not generalise from 3,700 real if nodes; 45,000 synthetic programs raised dev from 52% to about 58%). CUT: 1,803 nodes, 67.4% per row (cat 83.6%, lcat 64.7%), whole-wish 37.4% (dev 77.4%: worse on bigger programs).

## TESTED vs PROPOSAL
TESTED: all above (except the untested items). PROPOSAL: much more real if data; a joint cut scorer consistent across rows; a learned "is this root move plausible" check; wishes for forward-only parts (fold, sindex, mod); shrinking long counter-examples.

## Limits
Hand fallbacks still present (IFBANK=3, CUTHAND). 40% line too high for what was built. Heads 8-9 min training each, width 96. 20 s real-time cap on a shared PC (v1 80.6% here vs 81.1% before). Q6 skips long counter-examples. Test subset every ~4th program.

## Files and re-run (toyworld/split2/)
PASS_LINES.md, heads_enc.ts, dump_heads.ts, synth_if.ts, train_heads.py, heads.ts, gen2.ts, run2.ts, summarize.ts, subcmp.cjs, prof.cjs, run_final.sh, head_if.json, head_cut.json, feat/ (about 1.2 GB), results/, prof/. `sh run_final.sh`; `node summarize.ts final_main hid|test`.
