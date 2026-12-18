# M12: PROOFS INSIDE: lists, records, lengths, map/filter/fold in Lean (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session re-ran check.py (92 s): SUMMARY PASS.)

## Summary
1. Built the bridge from library laws and spec statements into the existing Lean model (trans.py) + one fixed proof script (no per-law hints) + ~40 general list/record theorems (map fusion, length of map, filter sub-list, fold over append, join associativity, record get/set...).
2. 97 of 97 library laws PROVEN in Lean (was 5), exact for all values incl. NaN and -0; standard axioms, 0 sorry, no premise. 21 of them are identities after renaming; 76 say something real.
3. 283 statements about list/record concepts PROVEN (length, prefix, sub-list, same items, sorted).
4. Controls: 329 planted false laws + 300 planted false statements (each confirmed false by the JS evaluator): Lean accepted 0.
5. MOVES TABLE: 66 law moves + 18 general moves (each = a Lean theorem + a pattern), self-tested on 485 random instances: 0 wrong; EqM.inst_law proves a law holds for ANY sub-expressions in its holes.
6. Kernel sha unchanged.
7. Gaps: statements about NUMBER results mostly unproven (5 of 40); the moves table is NOT yet wired into the loop.

## Files (model/proofs/)
PASS_LINES.md, MOVES.md, check.py, run_all.sh, ProofsLib.lean, ProofsLib2.lean, ProofsStmt.lean, ProofsLaws.lean, lean/, trans.py, moves.py, out/ (laws_m12.json, stmts_final.json, moves.json).
`python check.py` (about 2 min).
