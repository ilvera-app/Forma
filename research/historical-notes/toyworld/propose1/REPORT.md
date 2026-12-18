# propose1: a learned piece proposer for big programs (2026-11-23 evening)
(Written by a helper agent; saved by the main session. Main session read every results/*.out summary line: all match.)

## Summary
1. Learned proposer for TWO slots: the cut point of lcat/cat, and the source list of map (pieces of any size become sub-wishes). Other slots still hand bank.
2. Pieces are GOOD alone: true cut in the proposals 93.5% (top-1 66.5%, top-3 87.4%) vs hand cuts 52.3%; map sources of 24-28 nodes found that no hand bank can make.
3. Whole programs do NOT rise: big 40: hand 7 and 6, learned 5 and 5, both 8 and 9 (noise +-3).
4. Strict oracle "no legal move": hand 30-32, learned 25-26, both 24. Target <= 10: FAIL.
5. Hidden 60: hand 46, learned 45, both 47, 0 WRONG. Fresh 41-60: hand 2, learned 3, both 4 (of 40).
6. Learned-only is worse on mid programs (drops the hand sibling forms); "both" is the safe choice.
7. Learned arm turns "out of time" into "too deep": the depth-first search still wanders.
8. All WRONG = the known control-char case (edge1's fix not switched on here).
9. Pass lines: P1 P2 FAIL; P3 P4 P5 P6 PASS. Main aim FAILS.
10. Reading: two slots are not the block by themselves; the cut family and body bank are still hand-made, only the ranking is learned.

## Files (toyworld/propose1/)
PASS_LINES.md, gen_p.ts (PROP=none|learned|both, ORACLE=98|99), piece.ts, piece2.ts, train_*.py, data/, results/. `PROP=both sh arm.sh N_both_a 2`.
