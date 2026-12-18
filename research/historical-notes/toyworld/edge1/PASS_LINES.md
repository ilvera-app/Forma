# edge1 pass lines (written BEFORE the final runs; not to be changed)

Idea tested: questions from TYPE-ORDER boundaries (value, neighbours in that type's order, -0 / NaN / +-Inf / "" / "\u0000" ...) of every literal in the old program AND our candidate, CROSSED with boundary values of the other inputs (pairs, triples). Code: edgegen.ts. "Before" = the existing best question set of each pipeline, run by the same code in the same session; "after" = before + edgegen questions (+ the -0 de-duplication fix in outside2).
Pipelines: (C) core1_fix2: before Q6, after Q7 (= Q6 + edge questions); fresh seeds 6 and 7, 60 per bucket (180 programs each). Judges = fix2's three sets, unchanged.
(O) outside2 part A: before = outside2 questions, after = + edge questions; seed 5 (known 3 wrong), fresh seeds 6 and 7, 60 per bucket. Judges = outside2 judge.ts + judge2.ts, unchanged.
(S) scale1 wrong cases (the program test_1-25 under models W2D3 and W2D2): rebuilt with the edge questions; plus the 40 big test programs with model W2D3, before (same code, edge off, same session) and after.

L1. Counts add up (built = right + wrong; + can't = all); 0 built programs fail their own answers.
L2. WRONG = 0 (right or can't, not wrong) on: the 3 known outside2 cases (seed 5 #58, #106, #150), the scale1 wrong program (both models), and BOTH fresh seeds 6 and 7 of C and of O (every program).
L3. Built rate (all programs) after is not lower than before by more than 1 point, for each of: C seed 6, C seed 7, O seed 5, O seed 6, O seed 7, S (40 big programs, W2D3).
L4. Oracle questions per program after are at most 3x before, for each of the same six runs (mean over programs).
L5. Every remaining WRONG (before or after) is listed with its first differing input.
L6. At most 2 processes at once; everything started is killed at the end.
A line that misses by any amount is reported as FAIL.
