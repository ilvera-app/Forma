# taste2: taste as refinement rounds (toy world, 2026-11-23)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. Rounds keep the solve rate exactly: 1200/1200 after every round (round 0 = raw-A, k=1 then widen).
2. Wrong 0 in all 18 result files (3 proposers x rounds 0..5), both core.ts evaluators + numpy. "Can't" 0.
3. Taste now costs NO solve rate (taste1's best lost 2 points).
4. Size over best: round 0 1.197. C2 (taste model, widen to k=2) 1.058 in round 1, 1.055 from round 2. C1 (taste model, k=1) 1.085 round 1, 1.074 by round 3.
5. Almost all gain in round 1 (the root); rounds 2-3 add a little; 4-5 nothing.
6. Depth over shallowest 0.07-0.10 (round 0 0.09): no loss.
7. Cost: total checks per wish 3.3x round 0 (C1) and 4.64x (C2) at round 3 (round 0 = 16.0 checks).
8. Pass lines (unchanged): wrong, solve, depth, monotone PASS for all three. Size <= 1.05 at round 3 FAILS for all (C1 1.074, C2 1.055, AC3 1.146). Checks <= 4x PASS C1, AC3; FAIL C2 (4.64x). No proposer passes every line.
9. At equal checks vs taste1: C2 round 1 = 1.058 / 100% / 45.8 checks; raw-C k=2 = 1.061 / 99.9% / 81; raw T3 = 1.066 / 97.8% / 25.
10. PROPOSAL: stop spending checks once a round accepts nothing (about a third of the cost).

## Setup
Same 1200 test wishes as splitter_v2. Round r: all subtrees at depth r-1 of the CURRENT program get a smaller alternative proposed; subtrees under 4 parts skipped; a proposal kept ONLY if rebuilt exactly AND strictly fewer parts (or same parts, fewer levels); never deeper than the old. All checks counted. Proposers: C1 raw-C k=1; C2 raw-C k=1 then k=2; AC3 raw-A restricted to the 3 splits raw-C likes best.

## Per round
| proposer | round | solved | size | depth | checks mean | x round 0 | accepted |
|---|---|---|---|---|---|---|---|
| all | 0 | 1200 | 1.197 | 0.09 | 16.0 | 1.00 | 0 |
| C1 | 1 / 2 / 3 / 5 | 1200 | 1.085 / 1.075 / 1.074 / 1.074 | 0.07 | 30.7 / 43.7 / 52.6 / 57.7 | 1.92 / 2.74 / 3.30 / 3.62 | 487 / 70 / 6 / 0 |
| C2 | 1 / 2 / 3 / 5 | 1200 | 1.058 / 1.055 / 1.055 / 1.055 | 0.10 | 45.8 / 63.9 / 74.1 / 79.8 | 2.87 / 4.00 / 4.64 / 5.00 | 606 / 22 / 0 / 0 |
| AC3 | 1 / 2 / 3 / 5 | 1200 | 1.147 / 1.146 / 1.146 / 1.146 | 0.08 | 32.1 / 46.2 / 55.3 / 60.2 | 2.01 / 2.89 / 3.47 / 3.77 | 246 / 8 / 1 / 0 |
Size never grew between rounds (monotone). C2 round 3 by wish size 10..15: 1.030, 1.090, 1.027, 1.059, 1.034, 1.088; by d* 3/4/5/6: 1.028 / 1.058 / 1.058 / 1.088.

## Examples (C2)
- Wish 997 (best 14, depth 6): round 0 29 parts `if x then (y + (3 + (3 + 2))) else (if y then (y + (y + (3 + (3 + (3 + 2))))) else (3 + (3 + (3 + 2))))`; round 1 14 parts `y + (3 + (3 + (if x then 2 else (y + (3 + 2)))))`.
- Wish 544 (best 12): 26 -> 12 parts `x + (x + (x + (2 + (if y then 3 else x))))`.
- Wish 1070 (best 15): 36 -> 22, then stuck (local stop: no tried alternative found the smaller program).
- After round 5, 888 wishes at exactly the best size (421 at round 0).

## Meaning
- TESTED: the owner's idea works for correctness and solve rate: every round correct, nothing lost, undo = keep the old subtree.
- TESTED: most size gain from a single root re-split (wrong top-level choices cause most bloat).
- PROPOSAL: spend checks only where a subtree is much larger than expected; propose the root more than once (k=3); re-split two levels at a time.

## Limits
Toy (7 legal splits, leaves-only library); models not retrained (splitter_v2 raw-A/raw-C), same distribution. "Best" from the exact oracle in the toy. AC3 is the helper's own reading. One deterministic run.

## Files and re-run (toyworld/taste2/)
PASS_LINES.md, taste2.py, analyze.py, verify.ts, log_analyze.txt, out/results_{C1,C2,AC3}_R{0..5}.json, out/wall.json. `python taste2.py` (about 3.5 min); `node verify.ts out C2_R3` (each of 18); `python -I analyze.py`.
