# core1 pass lines (written 2026-11-22 BEFORE the final runs; not to be changed afterwards)

Final runs:
- `node crosscheck.ts 20000 20 1`
- `node split.ts 3000 5` and `BADRULE=1 node split.ts 3000 5`
- `node proptransfer.ts 2000 9` (report only, no pass line)
- `CAP=400000 SMAX=8 sh run.sh final 60 2 14` (180 hidden programs: 60 small 3-5, 60 mid 6-8, 60 big 9-12 parts; seed 2; dev runs used seed 1)

"Lost" = the builder accepted a program but it differs from the hidden original on at least one of 2,000 fresh inputs (= a WRONG result).
"Lost of built" = lost / built. "Can't" = builder gave up visibly (out of time or none up to size 8).

1. Core evaluators: evaluator A (hand-written meaning) vs evaluator B (printed JavaScript run by node): 0 mismatches on 20,000 programs x 20 inputs;
   0 value JSON round-trip failures; all 6 must-fail controls (naive JS variants) caught.
2. Split rules: 0 kernel-check failures over all (node, child) pairs of 3,000 random programs (3 random witnesses per don't-care);
   the bad-rule control (BADRULE=1) gives > 0 kernel-check failures; every rule-bearing idea is exercised at least 30 times.
3. Every built program meets its own wish exactly (re-run with evaluator A AND the printed JavaScript): 0 failures in all formats and settings.
4. Counting is complete: for every format and setting, built-same + built-lost + can't = number of hidden programs, and all three are printed.
5. [hypothesis, may fail] F2 lost-of-built <= F1 lost-of-built at every N in {1, 2, 4, 8, 16, 32} (all 180 programs).
6. [hypothesis, may fail] F3 with 64 passes in a row: lost-of-built <= 2% (all 180 programs).
7. [hypothesis, may fail] F1 with 64 examples: lost-of-built <= 5% (all 180 programs).
8. The final format run finishes in under 60 minutes wall time on this PC.
