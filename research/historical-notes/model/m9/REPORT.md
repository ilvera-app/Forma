# M9: binders, root statements, bigger thinker (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read results_all.txt: matches.)

## Summary
1. Pass lines NOT reached. Learned-only big 40 stays at 9-12 of 40 (thinker2: 10).
2. Binders (map/filter with element-row sub-problems): 9/40 alone; only 3 of 108 binder tries worked; fold/let not built (accumulator values are not in the parent table).
3. Root statements mined from the black box: 10/40 alone; the mined root statements are weak (2-4 each: "never fails", "is a list", length).
4. Extra "if split": 12/40 alone (within noise).
5. All together: learned-only 11/40; combined with the hand search 18-19/40 (the hand search makes 15-16 of those leaves).
6. Bigger thinker d=128 vs d=64: CUT 61.98% vs 61.98% (+0.0): model SIZE is NOT the limit at this data and step count.
7. 1 WRONG (a map body fitted to sample rows, wrong at 2^53-1) before a special-value probe was added; 0 after (a checker change, not a proof).
8. 25 of 29 unbuilt are "out of time": the loop has no good way to find a big composed child within 45 s.
9. Not measured: run-to-run noise.

## Files (model/m9/)
PASS_LINES.md, results_all.txt, summ.py, loop/, head9.ts, serve2.py, run_cfg*.sh, runs/ (d128.npz).
