# BT1: breakthrough tests (2026-11-25)
(Written by a helper agent; saved by the main session.)

## Summary
1. Test-time training: FAIL (14 of 68 open concepts solved over 3 seeds = 21%; line 30%); a time-matched plain control did as well: mostly sampling luck.
2. Execution/semantics auxiliary: FAIL (proxy 0.5725 vs 0.6175).
3. SIDE FIND: "RESTART": every sampling round take a FRESH random set of visible rows (no training, 5x samples): 173 and 171 of 186 right vs base 164, WRONG 0.
4. Cause: the old hard sweep keeps the first 6 visible rows and only adds counterexamples, so a bad first pick traps a concept; many "open" concepts were not hard, just unlucky rows.
5. Not tested: TTT on top of restart; argument-permutation augmentation.
Files: bt1/ (PASS_LINES.md, loopc/dec_bt.py modes, runs/aux2.pt).
