# Pass lines (written BEFORE the final test on 7, 8, 9 parts; not to be changed after)

Written 2026-11-22 after training and after the check on held-out 5-6 part wishes (val6: model k=1 solved 74/74),
before `python splitter.py run test` was ever run.

Reference = the 74 held-out 6-part wishes (val6). Test = 300 sampled wishes each of 7, 8, 9 parts (never trained on).

1. WRONG = 0. Every returned program, in every variant and every size, gives exactly the wish,
   checked by BOTH evaluators of core.ts (behavior and behavior2) in verify.ts. Any wrong program = FAIL of the whole test.
2. NO DROP WITH SIZE (the main line). Model with 1 proposal per node, no backtracking (k=1):
   solve rate on 9 parts >= (solve rate on val6) - 5 points. Same for 7 and 8 parts.
3. FEW CHECKS. With fallback to the engine (variant c), median checks per wish on 9 parts <= 1/5 of the engine median on 9 parts,
   AND mean checks per wish on 9 parts <= 1/5 of the engine mean on 9 parts.
4. SHALLOW. Model k=1: median rounds (tree depth) on solved 9-part wishes <= engine median depth on 9 parts + 1.
5. TOP-K HELPS. Model k=8 solves >= 99% of 9-part wishes.
