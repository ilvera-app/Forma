time: 2026-12-07T21:52:54.041Z
source: agent-ab29a2452d91971e2.jsonl
(helper output, saved verbatim; not owner text)

TX1 FAIL. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\tx1\REPORT.md (pass lines in PASS_LINES.md, written before any result).

Scope gap: I mined only 136 of the 454 repos, which gave 12,709 function versions. The PC sat at 100% CPU from other jobs, so my Idle miners got about 1 repo per minute and I killed them. The code is ready to rerun on the rest. A time-split inside repos was not done. Near-duplicate and vendored-code checks were not done either. Only exact cross-repo copies were removed (66 rows).

Setup:
- Parser: TypeScript only. Git read-only. Nothing run from repos.
- Labels, 365-day horizon, from git history: fix (1,769 versions), rewrite by refactor commit (831), survive (5,577).
- Features: open-ended hashed bag of AST path contexts, API calls, identifier statistics and block shapes, plus PPM-style n-gram models over tokens and over AST kinds.
- The taste score T was trained only on survive vs changed, split 5-fold by repo.

Results:
- Fix prediction, pooled: T AUC 0.607 [0.575, 0.636]. The best baseline (size, complexity, churn, authors, age together) gets 0.649. Adding T to the baselines gives 0.652, so T adds nothing.
- Rewrite prediction: T 0.572, baselines 0.594.
- Matched on size and age: T falls to 0.538 (fix) and 0.527 (rewrite), below the 0.55 line.
- Shuffled-label control (labels shuffled inside each repo): 0.548 for fix, outside the 0.47-0.53 band. So the control itself is not clean, probably repo effects.
- Transfer, refactor pairs ("after" scores higher):
  - All 454 pairs: 59.5%, against 56.7% for "shorter".
  - The 268 pairs from repos never mined: 55.2%. This is the clean number.
  - The 186 pairs from repos I did mine: 62.9%, but those repos were in training, so it is contaminated.
- Transfer, bug pairs (fix side scores higher): 49.3% on all 145 and 49.2% on the 60 eval-half pairs. "Longer wins" gets 82% and 79%.
- Transfer, my rulings (127 decisive): T 57.5%. "Shorter" gets 83.1%.
- No "one taste" claim. X1 and X2 both fail, and so does every other line except pooled fix AUC >= 0.60.

Top features (hashed, names from a 1,498-function vocabulary):
- Toward survival: no semicolons, single return, 1 parameter, `Object.keys`, `.slice`, `let`, `for` loops.
- Toward change: `var`, regex literals, `.replace`, `.test`, `isNaN`, `new Date`, 3 or more parameters, double quotes.
- This reads as repo style and kind of job, not good code.

Hand check (30 refactor pairs):
- Cleanup and style commits get a small plus.
- Perf commits score near zero or negative.
- Two big misses are not taste: `any` to `unknown` (-0.60) and "lilconfig to js" (-1.85).
- I read the commit subjects and scores, not the full code.

3 next ideas (proposals):
1. Finish the 318 unmined repos when the PC is free, with a time split.
2. Use survival only among behaviour-identical twins, so size and job area cancel.
3. Learn taste per repo or per job type from that repo's own survivors.

Drop this line if a full 454-repo run with a time split still gives matched AUC under 0.55 and fix-side transfer at a coin.

My miner processes are stopped. I did not touch e2e, pv4, night*, the Lean kernel or Ilvera OS.
