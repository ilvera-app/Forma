# diffuse1: whole sketch + review rounds vs top-first (2026-11-23 evening)
(Written by a helper agent; saved by the main session. Main session read results/summary_all.txt: every line matches the tables.)

## Summary
1. Built a whole-tree SKETCH with review rounds (fix the worst parts at any depth, root included; keep a fix only if the whole sketch gets better), same picker/bank/checks/caps as scale1.
2. Big 40 (26-40), two runs: TOP 6 and 6 (1 WRONG each); SKETCH 9 and 9 (0 WRONG). 1.5x, not the 2x line.
3. Hidden 60: TOP 46, SKETCH 50, 0 WRONG.
4. Built % per size 3-11 / 12-25 / 26-40 / 41-60: TOP 65.0 / 32.5 / 15.0 / 10.0; SKETCH 72.5 / 40.0 / 22.5 / 7.5.
5. The curve is NOT flatter: both fall steeply with size; at 41-60 equal (3 vs 4 of 40).
6. WRONG: all 5 (TOP 3, SKETCH 2) are the known "\u0000" edge (edge1's questions were not used here).
7. In the 3 shown examples the final good step is always a fix of a HIGH node (depth 0-1) that deep fixes could not find: "nothing locked" does matter.
8. Cache alone gives +1 (TOPC 7); so the gain is mostly the review rounds, but 7 vs 9 is within noise.
9. Failures still mostly "out of time": a review round is not cheaper than a search step. The sketch still uses the hand piece bank.
10. Pass lines: D2 D6 D7 PASS; D1 D3 D4 D5 FAIL. "Review rounds beat top-first" NOT shown; small real gain at mid/big, none at 41-60.

## Files and re-run (toyworld/diffuse1/)
PASS_LINES.md, diffuse.ts, fastgen.ts, run.ts, runset.sh, run_final.sh, gen_fresh.sh, report.ts, fresh/, results/. `sh run_final.sh` (about 90 min), `node report.ts`.
