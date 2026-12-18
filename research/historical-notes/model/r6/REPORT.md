# R6: the FIRST REAL MIGRATION DEMO (es-toolkit + just -> Python) (2026-11-24 evening)
(Written by a helper agent; saved by the main session. Main session read out/SUMMARY.txt: matches.)

## Summary
1. 189 real functions (es-toolkit array/math/string, just array/number/string); 64 readable as black boxes (core types, no callback, no throw); 125 can't, each with a reason.
2. Built by the full model (whole-project loop + learned decoder): 6 of 64 (9.4%), printed to Python, WRONG 0 (bit-exact vs the original JS on 3,260-12,828 inputs each).
3. PROVEN 0 (the lifter could not lift those 6: loops, optional params): all tested-only.
4. The loop's own check missed 1 wrong program (unescape built as identity); the aimed check from source literals caught it; 4,000 random inputs did not.
5. Only 2 of the 6 are real work (sum, toFilled); 4 are near-identity.
6. Can't-read: callbacks 34, throws 30, rest params 19, unions 15, other types 13.
7. Readable but not built: the vocabulary lacks LOOPS with state, STRING/LIST METHODS (slice, trim, case...), REGEX, optional args, exact NaN/-0 handling over > 8 nodes.
8. Honest: the pipeline works end to end on real code (READ -> REBUILD -> PRINT Python -> CHECK), but the current model builds almost none of real functions.

## Files (model/r6/)
PASS_LINES.md, extract6.mjs, ts/read6.ts, ts/srv6.ts, run6.py, ts/print6.ts, jsrt.py, ts/check6.ts, summary6.py, out/ (SUMMARY.txt, py/*.py, examples.md).
