# M15: learned next-state subgoals + loop templates (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/b1_final_summary.txt: matches.)

## Summary
1. A next-state head proposes the step-by-step states of a fold (ExeDec style); the checker keeps them only if the last state equals the table on all rows.
2. States exactly right for 41.9% of 647 held-out folds; wrong-spec control 1.2%. PASS.
3. HONEST: the learned head adds +1 over "first accepted guess" (339 vs 338): the hypotheses are made by code and the CHECKER does almost all the work: a ranker, not a learned generator.
4. Fold bodies realised: 11.7% (old way 7.1%, ceiling with true states 17.6%), control 0.3%. Pass line 30%: FAIL. The small body search (size <= 7) is the limit.
5. On the real binder-blocked parents: 0 of 15 folds closed (8 had the source list missing from the pool). FAIL.
6. Big 40 learned-only: 7/40, 0 WRONG (noise vs 8-9): the template almost never fired.
7. Only ~42% of folds are reachable by the state vocabulary; record accumulators 0 of 150.

## Files (model/m15/)
PASS_LINES.md, traj.ts, mkfeat.ts, train_head.py, head_m15.json, real.ts, b1.ts, e15.ts, lrn/, out/, run_all.sh.
