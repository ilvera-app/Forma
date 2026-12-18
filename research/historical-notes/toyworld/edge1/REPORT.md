# edge1: type-order boundary questions, crossed (2026-11-23 evening)
(Written by a helper agent; saved by the main session. Main session recounted results/*.jsonl verdicts: outside2 fresh seed 8 before 2 WRONG, v2 0; seeds 5 and 7 v2 0; scale1 big 40 with edges 6 built 0 WRONG.)

## Summary
1. ONE general mechanism (edgegen.ts), no rule per bug: for every literal in the old program AND the candidate, ask at the value and its neighbours in that type's order, then CROSS with boundary values of all other inputs (pairs, triples), budget about 500 extra questions.
2. Numbers: x, -x, nextUp/nextDown, -0, NaN, +-Infinity, 0, +-1, +-0.5. Strings (UTF-16 order): neighbours, "", "\u0000", "\u0001", " ", "\u001f", "￿".
3. Fixed: the 3 known outside2 wrong cases (-0, NaN clock, negated literal) and the scale1 control-char case (2 models).
4. Found a plain bug: outside2 used a Set for numbers, which treats 0 and -0 as one value, so -0 was never asked.
5. v1 (the pass-line runs) still had 1 WRONG on seed 5 and 1 on seed 7: a string LENGTH next to a number literal (slice(p,0,10) needs a string longer than 10).
6. v2 (written AFTER seeing those) adds string lengths c-1, c, c+1 for number literals: WRONG 0 on seeds 5, 7 and fresh seed 8 (was 2 wrong). Only seed 8 is fresh for v2, run once.
7. core1_fix2: 0 WRONG before and after on fresh seeds 6, 7 (+9% questions; nothing to fix there).
8. Questions cost 1.01x-1.69x mean.
9. Pass lines: L1 PASS, L2 FAIL (v1 seed 7 one wrong), L3 FAIL (built -1.1 points on seed 7, timeouts), L4 L5 L6 PASS.
10. Honest: testing fixed 4 families with one mechanism, but each round found a NEW family. Testing alone never closes it; proof must. Untested families: list shapes, unicode pairs, huge numbers.

## Files and re-run (toyworld/edge1/)
PASS_LINES.md, edgegen.ts, build2.ts/run2.ts/summ2.ts (outside2 copy; EDGE=1 EDGEV=2 EBUDGET), fix3.ts (core1_fix2 copy Q7), run_s.ts/summ_s.ts (scale1 copy), jobs*.txt, results/.
