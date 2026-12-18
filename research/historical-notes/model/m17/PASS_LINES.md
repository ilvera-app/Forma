# PASS LINES for model/m17 (M17: the SUM sort + real-shaped data), written BEFORE the final runs. Never changed after.
Test set (final) = REAL WHOLE-REPO held-out (10 repos never seen), NO-TWIN graphs (real4 splits.json repo/heldout_no_twin), all concepts with >= 12 table rows.
Protocol = E81/E86: fit on the EVEN rows of the table (counterexample loop, 4 rounds x 96 samples), "right" = fits AND equals the table on the untouched ODD rows. Wrong-spec control = loop outputs rotated by 7.
Toy-only decoder = the old net_final (E81/E86 base, 10.8%) run by the OLD code on the old-expressible items of the same set (items it cannot express count as 0 for it).
Measured before the lines were written (coverage only, no decoder run): no-twin whole-repo concepts with >= 12 rows = 206; expressible by the OLD rule = 33 (16.0%).
Dev set (for looking, never in the final counts) = 150 concepts from the by-file held-out split, repos not in the 10 held-out repos.

C1  COVERAGE: the share of the 206 no-twin whole-repo held-out concepts that the new vocabulary can express (every sort known, >= 12 rows left after dropping rows outside the sorts) is at least 2x the old share: >= 32.0% (>= 66 of 206).
C2  EVALUATOR: the new ideas (typeis, case, up, null, absent) run in the evaluator with 0 evaluator errors on all generated real-shaped programs, and a second reading (the printed-case check in report, 300 programs, python reference) agrees on every row. (If no second reading is built, C2 is reported FAIL.)
C3  DATA LOOKS REAL: in the real-shaped data, at least 40% of items have a union/any typed input, at least 15% of programs use typeis or case, and the signature mix is copied from real train concepts (share of items with a union input within 10 points of real train).
D1  MAIN: right-on-untouched-rows of the M17 decoder (toy + real-shaped data) on the final set is >= 2x the toy-only decoder's count on the same set (toy-only counts 0 on items it cannot express).
D2  CONTROL: the wrong-spec control's right count for the M17 decoder is <= half of its real-spec right count.
D3  NO LOSS: on the items the old decoder can express (same rows), the M17 decoder's right count is >= the toy-only decoder's right count.
D4  SUM SORT MATTERS: at least 5 of the M17 decoder's right items have a union/any typed input and non-constant output.
Report also (no pass line): same numbers on all 300 whole-repo held-out concepts (twins included), non-constant-output only, and the ablation "new vocabulary, toy data only".
A line is PASS only if met exactly; a miss is FAIL. Never round a failure into a pass.
