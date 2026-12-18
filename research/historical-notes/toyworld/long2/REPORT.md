# long2: the long edit task WITHOUT the call hint (2026-11-23 night)
(Written by a helper agent; saved by the main session. Main session re-ran `node summ.js final`: matches; the failed first attempt is kept in results/run1_failed/.
NOTE: the fix (pivot probes) was added AFTER the first final run failed, then everything was re-run on the same seeds. Pass lines unchanged, but the re-run seeds are not fresh for the fix.)

## Summary
1. No call hint: the builder may use ANY already rebuilt function; a behaviour-only ranker (trained on train repos) offers 5 (then 15); it may also inline.
2. WRONG functions after any step: 0 in all 7 runs (N up to 300, 105-110 edits each).
3. FIRST final attempt FAILED: at N=300 one function was wrong from step 26 (an `eq(x, constant)` copy; random probes never hit x = the new constant). Fix: "pivot probes" (feed the old/new answer values into parameters). Re-ran all.
4. Built at first rebuild 90-100% (N=300: 95.3%); can't = legacy, never wrong.
5. Structure is FREE: at N=300 only 30% of old call edges kept; 165 of 237 functions keep NONE of their old callees; 97 new edges.
6. Dependents found from behaviour only: the system's own check set missed 0; full rechecks found 0 wrong.
7. Stale copies caught and repaired in the same step: 90 at N=300.
8. Planted errors 10/10 caught at their own step; a weak check let errors live up to 40 steps.
9. Median CPU per step N=300 2.6x N=10 (pass line 3x); the mean is 5.3x (heavy steps).
10. All pass lines PASS. Limits: toy functions (size 3-6); rebuild order / "lower id only" is still a small hint; one seed at N=300; deeper derived constants may still be missed by pivots.

## Files (toyworld/long2/)
PASS_LINES.md, rank.ts, train.ts, builder.ts, enum_lib.ts, repo.ts, run.ts, run_all.sh, summ.js, stats.js, results/ (run1_failed/). `node train.ts`; `sh run_all.sh`; `node summ.js final`.
