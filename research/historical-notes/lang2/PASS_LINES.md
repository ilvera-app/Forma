# PASS LINES for lang2 (Math calls). Written BEFORE the final run (run_all.sh -> FINAL_RUN.txt). Not to be changed afterwards.

Each line is a test that can fail. The final run passes only if every line holds.

1. Old slice, same objects: `relift_slice.js` prints `old lifted 180 same object 180 different 0`.
2. Old slice, printers: `run_diff.js` on the 180 functions prints `TOTAL MISMATCHES 0` (C, Python, JS, TS all 0).
3. Old slice, independent Python check: `py_check.js` prints `PY_CHECK TOTAL MISMATCHES 0`.
4. Hand tests lift: `tests/hand.ts` gives `functions 54 lifted 54 can't 0` with the lang2 lifter, and `lifted 0` with the old lifter (model/liftlib.js).
5. Must-refuse tests: `tests/cant.ts` gives `functions 14 lifted 0 can't 14`.
6. Hand tests, printers: `run_diff.js` with N=20000 prints `TOTAL MISMATCHES 0`.
7. Hand tests, independent Python check: `py_check.js` prints `PY_CHECK TOTAL MISMATCHES 0` (Python printer, Python evaluator in moves.py, TypeScript printer).
8. Move list: `test_moves.py` prints `TEST_MOVES FAILURES 0` (old 30 moves unchanged, 72 legality checks, round trips, 500 random legal objects type-correct).
9. 500 random legal objects (many Math calls): `run_diff.js` prints `TOTAL MISMATCHES 0` and `py_check.js` prints `PY_CHECK TOTAL MISMATCHES 0`.
10. Control (must FAIL): naive C/Python printers (NAIVE=1) give C mismatches > 0 and Python mismatches > 0.
11. Control (must FAIL): each of the 10 naive Python helpers (round, round2, ceil, trunc, floor, sign, sqrt, max, min, abs) gives Python mismatches > 0 in `py_check.js`.
12. Call mutants: `mutate_calls.js` on the hand tests: 220 mutants, `unmutated rejected 0`, caught 210, and the 10 survivors are exactly:
    tIsInt #0 floor->ceil, tIsWhole #1 trunc->round, tIsSquare #0 round->trunc, tIsSquare #2 round->trunc, tCmpMath #2 drop ceil, tCmpMath #3 drop floor,
    tMixed #6 drop min, tMixed #12 drop round, tMixed #13 drop trunc, tSignOfZero #0 drop sign.
    (8 of them behave the same as the original: shown by reasoning plus 2,000,000 random inputs each; 2 (tIsSquare round->trunc) are REAL misses of the checkers, counterexample n = 1600000040000000.)
    The same 10 survive in all four printed languages.
13. Counterexample check: for n = 1600000040000000 the original tIsSquare gives false and the tIsSquare #0 round->trunc mutant gives true.
14. Old general mutants on the old slice: lang2 `mutate.js` gives the same as the old `slice/mutate.js`: `mutants 495 killed 494 survived 1`, unmutated mismatches 0.
15. Coverage (metadata count, rules in coverage_count.js): fit BEFORE 184, fit AFTER at most 185 (functions with >= 1 parameter).
16. v1 chain copy with the unchanged model checkpoint ckpt2_v2d.pkl on tests/demo.ts: area REWRITTEN, isBig REWRITTEN, pct CAN'T, clampIt CAN'T.
17. worldmodel/audit.py: 24 PASS, 0 FAIL (nothing there was changed).
