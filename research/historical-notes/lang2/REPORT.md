# lang2: built-in Math calls on the exact side (2026-11-22)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. The exact side now handles Math.floor, ceil, round, trunc, abs, sign, sqrt, min, max. All work in lang2/; slice/, model/, worldmodel/ and the kernel were not changed.
2. min/max take any number of arguments: 3+ folded into pairs (exact in JS); 1 argument = itself; 0 arguments = -Infinity (max) / Infinity (min).
3. All 17 pass lines held in the final run (PASS_LINES.md written before; output in FINAL_RUN.txt).
4. Old 180-function slice lifts to the same objects, 0 mismatches in C, Python, JS, TS. Old mutants same as before (494 of 495). audit.py still 24 PASS, 0 FAIL.
5. 54 hand-written test functions all lift (old lifter: none); 0 mismatches in all 4 languages on 1.1 million cases each. New independent Python-vs-node check: 0, bit-exact incl. -0 and NaN.
6. Must-fail controls failed: naive C and Python printers 7,994 and 12,226 mismatches; each of 10 naive Python helpers swapped in alone 239-2,303.
7. Mutants: 220 made, each checker caught 210. 8 of 10 survivors behave exactly like the original. 2 real misses: tIsSquare with round->trunc differs only for huge inputs like 1600000040000000.
8. Coverage of the 8,435 real functions: 184 -> at most 185. 31 of the 44 number/boolean functions using Math also use names from outside the function.
9. Traps handled, each shown failing by a control: Python round() is banker's; floor(x+0.5) wrong at 0.49999999999999994; -0 results for round, ceil, trunc, sign; NaN and -0 vs +0 in max/min and C fmax/fmin/round; Python sqrt raises on negatives.

## What was added (copies in lang2/ only)
- Lifter (liftlib.js): `Math.f(x)` -> `{k:'call', f, a[, b]}`. Visible "can't" for: other Math functions (pow, log, random, PI), boolean argument, wrong arg count, spread, `Math.floor?.(x)`, local name `Math`, `const f = Math.floor`.
- Move list (moves.py): 9 new moves FLOOR CEIL ROUND TRUNC ABS SIGN SQRT MIN MAX, added at the end (30 old ids unchanged, checkpoints untouched). Legal only in a number hole; children are number holes. moves.py also has a Python evaluator with JS meaning.
- Printers: print.js (Python, C, JS, now TypeScript); pyprint.py (v1 TS and Python printers, from v1_apply.py).
- Checkers: verify_cands.js (propose-check-retry); run_diff.js also checks printed TS, more trap inputs.
- Independent check (py_check.js + py_driver.py): runs printed Python with real python, compares bit for bit with original TS in node; own input maker (random 64-bit patterns, every special double, halves); also checks the TS printer and the moves.py evaluator.
- v1 chain copy (v1_apply.py, v1_extract.js) with unchanged ckpt2_v2d: on a demo file area and isBig rewritten; pct and clampIt visible CAN'T (model has no Math moves).

## Test numbers (final run)
| Test | Functions | Cases | Mismatches |
|---|---|---|---|
| Old slice, 4 printers | 180 | 396,817 each | 0 |
| Old slice, independent Python check | 180 | 557,970 | 0 |
| Hand tests, 4 printers | 54 | 1,102,888 each | 0 |
| Hand tests, independent Python check | 54 | 291,036 | 0 |
| Random legal objects | 500 | 713,173 and 694,263 | 0 |
- For random objects the "original" is our own printed TS (checks C, Python, JS printers against the TS printer). 14 must-refuse functions all refused.

## Mutants
220 made (swap floor/ceil, round/trunc, min/max, abs/sign, sqrt->abs, drop a call); every checker and language caught 210; unbroken versions all accepted. 8 survivors equivalent (e.g. `Math.floor(x) === x` vs `Math.ceil(x) === x`; reasoning + 2,000,000 random inputs each). 2 real misses (tIsSquare round->trunc; n = 1600000040000000: original false, mutant true). The checker is a strong test, not a proof.

## Coverage (from cov_all.json metadata only; repos not on disk)
Count: at least 1 parameter, all params and return number/boolean. BEFORE: flags only from {div, mod, floatlit}. AFTER: may also have {math, funcvalue, object} together (a Math.x(...) call sets all three). Before 184 (2.18%), after at most 185 (2.19%); the new one is trpc jelly.ts line 69. Upper bound: the math flag also covers pow, log, random, isNaN, parseInt.

## Tested vs not
- Tested: everything above, CPU, these inputs.
- Not tested: any proof of the printers; a module-level `Math` hiding the real one; training the model on the new moves; the tokenizer still maps Math/floor to OTHER (unchanged to keep the old vocabulary).
- Proposal: add products of large near-integers to the input maker (catches the 2 tIsSquare misses).
- Next small part (proposal): read-only number constants defined outside the function (e.g. `const MS_PER_DAY = 86400000`): bound 185 -> at most 220. Then train a tiny model on the 9 new moves.

## Files (lang2/)
PASS_LINES.md, FINAL_RUN.txt, run_all.sh, tests/hand.ts, tests/cant.ts, tests/demo.ts, liftlib.js, moves.py, print.js, pyprint.py, run_diff.js, py_check.js, py_driver.py, verify_cands.js, mutate_calls.js, mutate.js, test_moves.py, relift_slice.js, lift_file.js, coverage_count.js, v1_apply.py, v1_extract.js, env.sh. Final run about 4 minutes CPU.
