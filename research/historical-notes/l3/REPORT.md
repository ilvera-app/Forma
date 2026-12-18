# L3: learning from own failures, in rounds (2026-11-25)
(Written by a helper agent; saved by the main session.)

## Summary
1. FAIL on the pass lines: held right per round 166, 166, 163, 170, 165 (WRONG 0 all); line was 172 and a steady rise.
2. Swings of ~5 roots per round = noise: the 186-root test is too small to see +4 gains.
3. Never-solved list (20): 2-5 solved per round, 8 of 20 at least once; odd-float numbers, text and record lists stay unsolved.
4. Vocabulary was NOT the cause on these projects: all failed programs are writable in the language.
5. Train-side failures fell (root-cause 20 -> 9) but that did not carry to held-out projects.
6. Verify head: predicts pass/fail well (AUC 0.937) but does not rank better than log-prob.
7. Old skill kept every round (KL + zaug recipe works).
8. Limits: neighbour tasks are inlined programs (no CALL training); no attention; 1 unexplained WRONG on a train project in round 2.
Files: l3/ (PASS_LINES.md, chain.sh, gen_nbr.ts, train_l3.py, runs/r1-r4.pt, out/).
