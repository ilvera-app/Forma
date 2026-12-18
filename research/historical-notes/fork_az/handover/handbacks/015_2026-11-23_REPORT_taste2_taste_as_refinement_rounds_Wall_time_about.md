time: 2026-11-23T00:34:37.593Z
source: agent-a0d64f62126cef801.jsonl
(helper output, saved verbatim; not owner text)

REPORT: taste2 (taste as refinement rounds). Wall time about 5 min of compute, no GPU, no installs.

SUMMARY (10 lines)
1. Rounds keep the solve rate exactly: 1200/1200 after every round. It equals round 0 and the same wishes are solved. Round 0 is raw-A, k=1 then widen, as in picker_vs_retry P1.
2. Wrong: 0 in all 18 result files (3 proposers x rounds 0..5). Both core.ts evaluators plus a numpy check. "Can't": 0.
3. Taste now costs no solve rate. In taste1 the best taste row lost 2 points (97.8%).
4. Size over best: round 0 is 1.197. Proposer C2 (taste model, widening to k=2) reaches 1.058 in round 1 and 1.055 from round 2 on. Proposer C1 (taste model, k=1 only) reaches 1.085 in round 1 and 1.074 by round 3.
5. Almost all the gain comes in round 1 (the root). Rounds 2 and 3 add a little. Rounds 4 and 5 change nothing.
6. Depth over shallowest: 0.07 to 0.10 (round 0 is 0.09). No loss.
7. Cost: total checks per wish are 3.3x round 0 for C1 and 4.64x for C2 at round 3. Round 0 is 16.0 checks.
8. Pass lines (written before the run, unchanged): wrong, solve, depth and monotone PASS for all three proposers. The size line (<=1.05 at round 3) FAILS for all three: C1 1.074, C2 1.055, AC3 1.146. The check line (<=4x) passes for C1 and AC3 and FAILS for C2 (4.64x). So no proposer passes every line.
9. Compared at equal checks with taste1: C2 round 1 is 1.058 / 100% solved / 45.8 checks. Raw-C k=2 is 1.061 / 99.9% / 81 checks. Raw T3 is 1.066 / 97.8% / 25 checks. Rounds give the same size with fewer checks than k=2 and with no lost wishes.
10. Next idea (PROPOSAL, not tested): stop spending checks once a round accepts nothing, which would cut about a third of the cost.

SETUP (TESTED)
- Test set: the same 1200 wishes as splitter_v2 (10-15 parts, 200 per size).
- Round 0: raw-A k=1, widening to k=2, 3 and so on. Checks are summed over the attempts.
- Round r (1..5): take all subtrees at depth r-1 of the CURRENT program and try a smaller alternative for each. Round 1 is the root, round 2 is level 1, and so on.
- Subtrees with fewer than 4 parts are skipped, because the leaf check already ran on them.
- A proposal is kept ONLY if its wish is rebuilt exactly (the check counts as 1) AND it has strictly fewer parts, or the same parts and fewer levels. Otherwise the old subtree stays. A new subtree is never allowed deeper than the old one.
- All checks are counted: the proposal's leaf and split checks plus 1 per accept check.
- Three proposers:
  - C1: raw-C taste model, k=1.
  - C2: raw-C k=1, then k=2 if that failed.
  - AC3: raw-A (safe) restricted to the 3 splits that raw-C likes best, k=1. This is my reading of "safe model restricted to splits that predict fewer parts".
- Proposals for the same wish are computed once and cached, but their checks are still counted each time.

TABLE PER ROUND (1200 wishes; size = parts/best at shallowest depth; depth = levels - d*)

C1
| round | solved | wrong | size | depth | checks mean (median) | x round 0 | accepted |
|---|---|---|---|---|---|---|---|
| 0 | 1200 | 0 | 1.197 | 0.09 | 16.0 (15) | 1.00 | 0 |
| 1 | 1200 | 0 | 1.085 | 0.07 | 30.7 (30) | 1.92 | 487 |
| 2 | 1200 | 0 | 1.075 | 0.07 | 43.7 (43) | 2.74 | 70 |
| 3 | 1200 | 0 | 1.074 | 0.07 | 52.6 (52) | 3.30 | 6 |
| 5 | 1200 | 0 | 1.074 | 0.07 | 57.7 (55) | 3.62 | 0 |

C2
| round | solved | wrong | size | depth | checks mean (median) | x round 0 | accepted |
|---|---|---|---|---|---|---|---|
| 0 | 1200 | 0 | 1.197 | 0.09 | 16.0 (15) | 1.00 | 0 |
| 1 | 1200 | 0 | 1.058 | 0.10 | 45.8 (31) | 2.87 | 606 |
| 2 | 1200 | 0 | 1.055 | 0.10 | 63.9 (44) | 4.00 | 22 |
| 3 | 1200 | 0 | 1.055 | 0.10 | 74.1 (54) | 4.64 | 0 |
| 5 | 1200 | 0 | 1.055 | 0.10 | 79.8 (58) | 5.00 | 0 |

AC3
| round | solved | wrong | size | depth | checks mean (median) | x round 0 | accepted |
|---|---|---|---|---|---|---|---|
| 0 | 1200 | 0 | 1.197 | 0.09 | 16.0 (15) | 1.00 | 0 |
| 1 | 1200 | 0 | 1.147 | 0.08 | 32.1 (31) | 2.01 | 246 |
| 2 | 1200 | 0 | 1.146 | 0.08 | 46.2 (45) | 2.89 | 8 |
| 3 | 1200 | 0 | 1.146 | 0.08 | 55.3 (54) | 3.47 | 1 |
| 5 | 1200 | 0 | 1.146 | 0.08 | 60.2 (56) | 3.77 | 0 |

Rounds 1-3 also changed little. Size never grew between rounds for any wish (checked, "monotone" True). Rounds 4 and 5 are in the files but were not required. C2 size at round 3 by wish size 10..15: 1.030, 1.090, 1.027, 1.059, 1.034, 1.088. By d* 3/4/5/6: 1.028 / 1.058 / 1.058 / 1.088. Large and deep wishes stay worst.

COMPARISON WITH taste1 (same test wishes, from its result files)
| variant | solved | size | checks mean |
|---|---|---|---|
| raw-A k=1 | 99.8% | 1.197 | 15.7 |
| raw-C k=1 | 91.2% | 1.072 | 13.9 |
| raw T3 (margin 2.0) | 97.8% | 1.066 | 25.3 |
| raw-C k=2 everywhere | 99.9% | 1.061 | 81.0 |
| taste2 C1, round 1 | 100% | 1.085 | 30.7 |
| taste2 C1, round 3 | 100% | 1.074 | 52.6 |
| taste2 C2, round 1 | 100% | 1.058 | 45.8 |
| taste2 C2, round 3 | 100% | 1.055 | 74.1 |

Equal-check reading: at about 45-53 checks, taste2 gives 100% solved at 1.058-1.074. Raw T3 uses 25 checks and loses 2.2 points. Raw-C k=2 uses 81 checks for 1.061 and loses 1 wish. The honest weak point is that the best size, 1.055, is still above the 1.05 line.

EXAMPLES (C2, real programs from log_analyze.txt)
- Wish 997 (best 14 parts, depth 6). Round 0 gave 29 parts: `if x then (y + (3 + (3 + 2))) else (if y then (y + (y + (3 + (3 + (3 + 2))))) else (3 + (3 + (3 + 2))))`. Round 1 gave 14 parts, equal to best: `y + (3 + (3 + (if x then 2 else (y + (3 + 2)))))`. The whole root was replaced in round 1.
- Wish 544 (best 12): 26 parts became 12 parts, `x + (x + (x + (2 + (if y then 3 else x))))`.
- Wish 1070 (best 15): 36 parts became 22 parts and then stayed there. This is a local stop: a smaller whole program exists but no tried alternative found it. Rounds only improve what the proposers can find.
- 584 of 1200 wishes never changed size under C2, mostly because they were already small. After round 5, 888 wishes are at exactly the best size, against 421 at round 0.

WHAT THE RESULT MEANS
- TESTED: the owner's idea works for correctness and solve rate. Every round is correct, nothing is lost, and undo is simply "keep the old subtree".
- TESTED: most of the size gain (1.20 to about 1.06) comes from a single root re-split. Deeper levels add little here, because wrong top-level choices cause most of the bloat.
- PROPOSAL, not tested: let the final rounds spend checks only where a subtree is much larger than expected. Allow the root to be proposed more than once (k=3). Let a round re-split two levels at a time.

LIMITS
- Toy world: 7 legal splits per wish and a leaves-only library. Models were not retrained. They are the splitter_v2 raw-A and raw-C models, and these test wishes are in the same distribution.
- "Best" is measured by the exact oracle in the toy only.
- The AC3 reading of "safe model restricted" is my own design choice. Other readings were not tried.
- Round 0 numbers match picker_vs_retry P1 (16.0 mean checks, 1200/1200).
- One run, no seeds to vary. The models are deterministic, so there is no noise from the rounds themselves.
- Pass lines were not changed after the run. Verdict: no proposer passed all lines.

FILES (C:\Users\ilver\Desktop\AI\toyworld\taste2\)
- PASS_LINES.md
- taste2.py (the rounds)
- analyze.py
- verify.ts (copy of the splitter_v2 one)
- log_analyze.txt
- out/results_{C1,C2,AC3}_R{0..5}.json and out/wall.json

RE-RUN (from toyworld\taste2)
1. `python taste2.py` with %LOCALAPPDATA%\Programs\Python\Python312\python.exe. About 3.5 min total.
2. `node verify.ts out C2_R3` for each variant and round (18 files).
3. `python -I analyze.py`.
Nothing outside toyworld/taste2 was edited. The only other-folder write is that Python may create __pycache__ in splitter_v2; I set dont_write_bytecode to avoid it.
