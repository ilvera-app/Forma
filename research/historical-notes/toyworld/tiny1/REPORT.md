# tiny1: why tiny boxes timed out, and the fix (2026-11-23 night)
(Written by a helper agent; saved by the main session. Main session read results/T*_summary.txt: all match.)

## Summary
1. CAUSE: the picker went depth-first down its first cheap guess and never gave up (mul(x,y) -> mul(_,0.5) -> ... depth 21), though mul(x,y) was in its own small-piece bank.
2. FIX: a plain small-size enumerator first (bottom-up up to 7 nodes over the box inputs, deduped by values on all rows incl. edge rows; milliseconds), a depth cap (depth <= predicted size + 2), enumerator also at sub-wishes (100 ms), 2.5 s for small root boxes.
3. Box test (329 boxes <= 8 nodes): 83.6% -> 89.7%; size <= 3: 93/98 -> 98/98.
4. PROGRAM LEVEL, big 40 (sizes 26-40), with the PERFECT (oracle) cut: region 6: 12/40 -> 33/40 (82.5%); region 4: 15/40 -> 36/40 (90%). 0 WRONG everywhere.
5. Without a cut (whole wish): 8 -> 9/40: no gain. So: CUT + reliable small boxes = big programs work.
6. LIMITS: the cut is still the ORACLE cut (from the old program's shape: measurement only); the 2.5 s root setting was chosen after looking at these same 40 (not fresh-tested); ~10% of boxes still fail (size 6-8, fold/map/filter).
7. Box-level "wrong" boxes (fit 16 rows, differ on fresh inputs) are caught by the program-level loop: final judge 0 WRONG.

## Files (toyworld/tiny1/)
enum.ts, tinygen.ts (FIX=1, DC, EALL, EMS, EMSR), boxes.ts, run_c.ts, results/. `FIX=1 DC=1 EALL=1 EMS=100 EMSR=2500 MODE=c1 RS=4 sh arm2.sh T2r4 1 test`.
