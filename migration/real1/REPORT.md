# real1: FIRST end-to-end test on REAL code: 180 real functions, READ -> REBUILD -> PRINT -> CHECK (2026-11-23 night)
(Written by a helper agent; saved by the main session. Main session read out/SUMMARY.md and out/check.json (175 rows): match.)

## Summary
1. 180 real functions (the slice from date-fns/ky/zod...): 175 built, 0 WRONG, 5 can't (97.2%).
2. All 175 match the original in JavaScript, Python and the core evaluator: 0 mismatches on 508,187 cases per language, bit-exact incl. -0 and NaN.
3. Prover: 174 PROVEN-EQUAL (99.4% of built), 1 UNKNOWN (an odd but tested program: 1 < 59.00000000000001 / f9(p1)).
4. All 5 can't = SIZE: they need 15-40 nodes; the builder reaches 8 (e.g. isLeapYearIndex, validateTime).
5. Black box held: READ and REBUILD never read the code text (scan 0 hits); constants (59, 400, 1000, 7) found by probing.
6. Structure differs from the original in 163 of 175 (mostly calls to other rebuilt functions).
7. 0.54 s per built function; 91 s per can't.
8. Must-fail control: 42 of 45 planted errors caught by the check inputs; the 3 missed need the program's own constants as inputs (with them 45/45). Pass line R6 FAILED as written.
9. HONEST: these 180 are the EASY 2.1% (numbers/booleans only). The other 97.9% of 8,435 real functions are blocked first by: object params 26%, dynamic 19.6%, string 11.6%, mixed 6.6%, nullish return 6.3%, object return 5.4%, dynamic return 5.2%...

## Files and re-run (real1/)
PASS_LINES.md, lib.ts, read.ts, rebuild.ts, print.ts, check.ts, control.ts, scan_blackbox.js, summary.js, tw/, out/ (SUMMARY.md, rebuilt.py, rebuilt.js, check.json).
`node rebuild.ts 0 1`; `node print.ts`; `node check.ts`; `node control.ts`; `node summary.js`.
