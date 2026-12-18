# ZS1: zoom at large scale (2026-11-25)
(Written by a helper agent; saved by the main session.)
## Summary
1. Accuracy is NOT flat with size (synthetic projects, WRONG 0 everywhere): long30 96.2%, long100 90.0%, long300 83.7% (1 project), long1000 71.2% (1 project, first pass only).
2. Rounds grow slowly (7.9 -> 15 for 33x size) and many concepts are refined per round (up to ~1,000): the parallel zoom part scales.
3. Time per root grows faster than linear (2.4 -> 9.8 s from long30 to long300).
4. Losses at size: fixed decoder budget, fragile exact leaves failing their own check (165 at long1000), cascades (43% of losses at long300).
5. Scaling the budget helps the first pass (+22 / +54) but not after counterexample rounds.
6. Thin samples: 1 project at 300 and at 1000.
Files: zs1/ (gen/gen_big.ts, data/, l15x6.sh, out/).
