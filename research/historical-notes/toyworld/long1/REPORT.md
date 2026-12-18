# long1: a long migration-like task (repo of N calling functions + 110 edits in a chain) (2026-11-23 evening)
(Written by a helper agent; saved by the main session. Main session read results/summary_final.txt (matches) and summed `wrong` over all 195 lines of final_N300_s11_normal.jsonl: 0.)

## Summary
1. Repo of N core-set functions that call each other (N = 10, 30, 100, 300; call depth 3-11), rebuilt from behaviour only, then 110 edits applied one after another.
2. WRONG functions after ANY step: 0, in all 8 runs (7 normal + one deep, depth 11). Cumulative-wrong curve flat at 0 from step 0 to 110.
3. Built at first rebuild 90-100% (N=300: 295/300); every function that calls another was built; the 5 can't are small base functions (kept as legacy, never wrong).
4. KEY FINDING: STALE COPIES. After an edit, 34% of checked callers (92/272 at N=300) no longer matched: the builder had copied the callee's old behaviour instead of calling it. The per-step caller check caught and repaired every one in the same step. Without it, errors would pile up.
5. Cheap check (only functions that can change) vs full recheck of the whole repo: 0 disagreements.
6. Planted errors: 5/5 caught at their own step in 3 runs (15/15). A weak check (200 random inputs) missed one and errors then stayed up to 8 steps and spread to callers.
7. Cost per step flat along the chain (N=300: 1007 -> 874 ms first vs last third); median flat across N (384 ms at N=300); mean at N=300 2.3x N=10 because of 5 heavy steps (L5 FAIL).
8. Prover at the end: 60-100% PROVEN-EQUAL (N=300: 71%), rest tested only.
9. Pass lines: L1 L2 L3 L6 PASS; L4 FAIL (one run refused 11.3% of edits; a refused edit never left a wrong repo); L5 FAIL (mean cost ratio 2.34).
10. HONEST LIMITS: toy, small functions (own size 3-6); the builder was TOLD which functions the old code calls (names + 2 decoys) = a hint from the old structure; "no hint" not tested. N=300 one seed.

## Files and re-run (toyworld/long1/)
PASS_LINES.md, repo.ts, enum_lib.ts, builder.ts, run.ts, run_c2.ts, summ.js, run_all.sh, results/. `sh run_all.sh` (about 25 min); `node summ.js final`.
