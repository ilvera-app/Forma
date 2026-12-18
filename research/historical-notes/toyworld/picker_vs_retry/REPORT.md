# picker_vs_retry: is the learned split picker really needed? (toy world, 2026-11-23)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. The learned picker is clearly needed in this toy. At 30 checks: learned 99.7% solved vs best cheap picker 1.8%. At 1000 checks: 100% vs 61% (random + iterative deepening) and 55% (simple score + iterative deepening).
2. Wrong programs: 0 of 5,176 returned (python evaluator + both core.ts evaluators).
3. Pass lines: H1 (budget 10) FAILED, H2 (budget 30) PASSED; hypothesis as written FAILS on H1. Reason: floor effect: a 10-15 part wish needs at least 10 checks, so the learned picker reaches only 7.5% at 10, others about 0% (gap 7.4, not 20).
4. The 20-point lead holds from 30 checks up: 98 points at 30, 38 at 1000.
5. REGISM warning: run-and-retry alone is NOT enough here (61% / 55% at 1000 checks, only with shallow-first search).
6. Learned ORDER inside the same retry search (P1b) equals P1 (99.8%): the gain comes from the learned order. Retry on top adds almost nothing (P4 99.8% with no retry; P1 100% with widening).
7. No wish where the cheap pickers beat the learned one, at any budget.
8. Retry helps the learned picker a little: P1 solves the 2 wishes pure k=1 misses (at 122 and 197 checks): +0.2 points.
9. About 20 minutes CPU.

## Table (1200 test wishes, 10-15 parts, % solved within budget)
| picker | 10 | 30 | 100 | 300 | 1000 | mean checks (solved) | median | wall s |
|---|---|---|---|---|---|---|---|---|
| P1 learned raw-A, k=1 then widen | 7.5 | 99.7 | 99.8 | 100.0 | 100.0 | 16.0 | 15 | 136 |
| P1b learned order + DFS backtracking | 7.5 | 99.7 | 99.8 | 99.8 | 99.8 | 15.7 | 15 | 97 |
| P2 random + feedback (DFS, depth 10) | 0.1 | 1.8 | 2.0 | 2.9 | 6.1 | 363 | 307 | 276 |
| P2id random + iterative deepening | 0.0 | 0.2 | 0.9 | 13.2 | 61.2 | 531 | 510 | 159 |
| P3 fewest-distinct-values + DFS | 0.0 | 0.5 | 2.2 | 4.8 | 8.9 | 409 | 261 | 348 |
| P3id same + iterative deepening | 0.0 | 0.0 | 0.9 | 6.5 | 55.5 | 534 | 516 | 217 |
| P4 learned, pure k=1, no retry | 7.5 | 99.7 | 99.8 | 99.8 | 99.8 | 15.8 | 15 | ~0 |
Wrong 0 in every row. Returned/"can't": P1 1200/0; P1b 1198/2; P2 73/1127; P2id 734/466; P3 107/1093; P3id 666/534; P4 1198/2.

Per depth at budget 30 (d* 2/3/4/5/6/7, n = 11/226/579/254/129/1): P1 100/100/99.8/99.6/98.4/100; P2 0/1.3/2.4/1.2/0.8/0; P2id 18/0/0/0/0/0; P3 0/0/0.5/0.8/0.8/0; P3id 0.
At budget 300: P1 100% every depth; P2id 100/65/0/0/0/0; P3id 100/30/0/0/0/0; P3 0/0/3.1/10.2/10.9/0. Cheap pickers solve only shallow wishes; at d* >= 4 almost nothing under 1000.

## Pass lines (written before the run, unchanged)
H1 budget 10, gap >= 20: FAIL (7.4). H2 budget 30, gap >= 20: PASS (97.9). Hypothesis "both": FAIL as written. W0 wrong = 0: PASS. W1 (info): cheap pickers NOT within 5 points at 300/1000. W2 (info): P4 vs P1 differ 0.2 points at 300/1000.

## Examples
1. Wish #13 (10 parts, d*=4): P1 found `if y then y else (if x then y else (3+(3+1)))` in 11 checks; P2id the same program in 526.
2. Wish #195 (10 parts): P1 122 checks `if x then (3+(3+(3+2))) else y`; P1b and P4 failed (wrong first pick); P2id 595 checks.
3. Wish #835 (14 parts): P1 197 checks; nobody else solved it.
4. Cheap pickers never solved a wish P1 did not; P1 beats P2id on 466 and P3id on 534 wishes at 1000.

## TESTED vs PROPOSAL
- TESTED: all numbers (1200 test wishes, 7 legal splits per wish, leaves-only library, splitter_v2 raw-A not retrained). Budget = leaf + split checks for all. Cache free; depth limit 10; P2 seed 1000 + index; P3 ties by index; P1 widening restarts with checks summed.
- PROPOSAL: with many more legal splits the learned lead should grow; a smarter non-learned score (e.g. a "can this child be built" check) might also be stronger. Neither tested.

## Limits
Only 7 legal splits per node (difficulty from depth, not branching). P3 is one simple score; P2/P3 get the best of two search styles (favours them). Budget 10 below the minimum (H1 near impossible; not changed per the rule). Model trained on the same distribution as the test (in-distribution only). One seed for P2.

## Files and re-run (toyworld/picker_vs_retry/)
PASS_LINES.md, pvr.py (imports splitter_v2, unedited), verify.ts, analyze.py, results.json, logs. `python pvr.py` (about 20 min); `node verify.ts`; `python -I analyze.py`.
