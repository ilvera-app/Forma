# selfplay1: does the picker learn from its own solved programs? (2026-11-23 night, SMALL scale)
(Written by a helper agent; saved by the main session. This replaces a copied speed1 REPORT.md that was in this folder.)

## Summary
1. Expert iteration built end to end (pool -> long-budget builder -> own solutions as records -> fine-tune -> bench).
2. Scale cut hard (crowded PC; first pool run killed by another helper): pools of 80, long budget 3.3x.
3. Pool solve rate: round 1 27/80, round 2 26/80: did NOT rise.
4. New records ~0.1% of the old 550k data: far too few to move the model.
5. 94% of own solutions differ from the generator's tree (the data is really new).
6. Single-step accuracy unchanged (84.0 -> 83.8); quick bench 13-14 of 40 for all pickers (noise).
7. WRONG: 1 in some quick runs (the known "\u0000" edge, edge questions not on); 3 in pool 2 (2 edge, 1 real builder mistake); none used for training.
8. Verdict: "too small to tell", not "it does not work". It also trains the OLD picker (operation-level), not the new concept thinker.

## Files (toyworld/selfplay1/)
PASS_LINES.md, pool.ts, recs.ts, ft.py, run.ts, par.ts, quick.sh, configs/, data/, results/, out/.
