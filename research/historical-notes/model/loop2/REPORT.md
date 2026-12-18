# M4b loop2: the combined model loop (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session read out/final_summary.txt: matches.)

## Summary
1. M4 loop + whole-realise-first for every concept + new proposal kinds (map lambda, bool and/or) + "if with big condition" cut (condition = a new boolean sub-concept) + the E24 condition gate.
2. Big 40 at 45 s: 16/40 (M4 12, old whole-wish builder 9), 0 WRONG. Pass line L2 (>= 18) FAILED.
3. Small/medium regression FIXED: 3-11 22/24, 12-25 11/24, 26-40 9/24: equal or better than both the old builder and M4 on EVERY bucket.
4. 120 s cap: big 40 18/40 (only 2 timeouts became builds).
5. 0 WRONG in every run. vs M4: 4 gained, 0 lost.
6. The big-if cut is used in 6 of 16 built big programs.
7. Time is still the limit: the realiser is ~98% of run time; 23 of 24 big failures are timeouts.
8. Pass lines L1 L3 L4 L5 PASS, L2 FAIL. Tuned only on tiny dev sets (9 programs).

## Files (model/loop2/)
loop.ts, cuts.ts, common.ts, head.ts, PASS_LINES.md, run_final.sh, sumf.ts, out/final_summary.txt. `sh run_final.sh`; `node sumf.ts`.
