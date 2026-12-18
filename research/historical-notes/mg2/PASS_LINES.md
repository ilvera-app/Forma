# MG2 PASS_LINES (written 2026-11-25 14:20, BEFORE the final runs). Never changed after.
(Before this file I only ran: unit tests of the new checker ops, small data-generator tests (<= 100 items), and nothing of the net, the realiser or the old loop.)

Libraries: the same 6 as MG1 (string-similarity, fill-range, dequal, js-levenshtein, ini, parse-numeric-range = 35 functions; READ tables copied from MG1, unchanged)
+ 3 more small held-out ones (escape-html, html-escaper, humps) READ fresh with the MG1 reader (no row of them is in any training data of MG2).
"Before" = MG1: 4 of 35 rebuilt.

M1 OLD LOOP (anti-forgetting): the ONE new net (same weights file) on the old 12-layer loop (f1/loopc harness, old-token mask, same script as F1): right >= 160 of 186 AND WRONG = 0.
M2 NEW LANGUAGE WORKS: every new construct family has a checker test that equals real JS (fold over chars / range / list with record accumulators, early exit some/every/find/findIndex,
   join/padStart/padEnd/repeat/template, Number()/String(), Map/Set get/set/has/size/keys, bounded recursion): 0 mismatches vs real JS on the unit cases.
M3 NEW SKILL (synthetic held-out items made by the MG2 generator, never trained on): the net + checker (same sampler as the realiser, K=96, 4 rounds) solves >= 30% of the held items in total,
   and >= 1 item in each family (loop over chars, loop over range, loop over list, early exit, coercion/string building, Map/Set, recursion). Solved = the checker accepts it on all rows AND on a fresh table of the same program.
M4 REAL: rebuilt on the 6 libraries >= 10 of 35 (MG1: 4). Rebuilt = exact-checked against the REAL function (as in MG1) and not a constant.
M5 NO MISMATCH: every rebuilt function: 0 mismatches against the real JS on >= 1000 fresh inputs (hang inputs left out and counted). Where the Rust printer can print it, Rust is compared the same way.
M6 OBJECT FIELDS: the new aimed object-field check (field names the code reads, both values true / false) REFUTES the known wrong MG1 program for fill-range stringify (it must not be exact-checked).
M7 CAN'T REASONS: every function that is not rebuilt has a plain reason; per library functions = rebuilt + can't.
M8 NO HAND-WRITTEN LIBRARY CODE: every rebuilt body is net + realiser output (hand-written = vocabulary, evaluator, generator, trainer, readers, printers).
Not a line: the share on the 3 extra libraries (reported only); how many loop / recursion / Map can'ts remain.
Domain note (always printed): "rebuilt" means equal to the real JS on the INPUT TYPES the READ inferred or probed, not on every JS value.
