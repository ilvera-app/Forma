# PASS_LINES (M12: PROOFS INSIDE). Written BEFORE the final runs. Never changed after.
Set from DEVELOPMENT runs (not from the final runs): dev laws run = 97 of 97 proven; dev planted run = 329 of 329 false laws rejected; dev statements run (40 per category) = 75 of 80 list/length statements proven, 5 of 40 number-result statements proven (those need real number proofs and are NOT a goal of this step).

Part 1: the 97 library laws (model/library/out/laws_final.json), re-proved in Lean over lists, records, lengths, map/filter/fold, numbers, text
- L1. >= 90 of the 97 laws proven in Lean (task example target was >= 40; before this step: 5).
- L2. Each proven law is a theorem for ALL values of its holes and params (exact: NaN and -0 included), standard axioms only (propext, Classical.choice, Quot.sound), 0 sorry, no extra premise.
- L3. >= 40 of the proven laws are about lists / records / lengths / map / filter / fold (not only numbers).
- L4. The 5 laws proven before this step are still proven.
Part 2: spec statements about list/record concepts (model/spec/out concept graphs: toy, long30, long100, real)
- S1. >= 200 DISTINCT statements about list/record concepts proven in Lean, not counting the trivial kinds ("never fails", "result is a seq/num/bool"). Statement kinds: length equations and bounds, prefix, sub-list, same items, etc.
- S2. Every proven statement is also never refuted by the JS oracle (1500 random typed rows): 0 refuted (checks that the Lean reading matches the JS meaning).
- S3. Statements about NUMBER results (finite, whole, in a range, ...): attempted on a sample, reported honestly; no pass line on the share.
Controls (must-fail)
- C1. >= 300 planted FALSE laws (small mutations of the 97 laws + 16 classic false laws; each confirmed false by the JS oracle) go through the SAME Lean script: 0 accepted.
- C2. >= 100 planted FALSE statements (confirmed false by the JS oracle): 0 accepted.
- C3. >= 90% of the planted failures are real proof failures ("unsolved goals" / tactic failed), not translation errors (so the control is meaningful).
General lemmas and the moves table
- G1. ProofsLib2 has >= 25 general theorems about lists/records/lengths/map/filter/fold (generic over the element type), all axiom-checked.
- M1. Moves table: >= 40 distinct law moves (after merging copies up to renaming) + >= 15 general moves, each = a Lean theorem proven in the same run, with its pattern.
- M2. Move self-test: for every move, random instances are rewritten by the matcher (moves.py) and checked by the JS evaluator: 0 bad (no rewrite found / wrong result / values differ).
- M3. Instance theorem EqM.inst_law: every law move is instantiated at closed terms in Lean (so a move applies to ANY sub-expressions), all accepted.
Hygiene
- K1. worldmodel/Kernel.lean sha256 starts a109d06941d54fd4 (unchanged).
- K2. 0 sorry and 0 axiom declarations in the new Lean files; every proven theorem prints standard axioms only.
- T1. check.py ends with SUMMARY PASS in <= 5 minutes (it re-checks pinned sets; the full runs are run_all.py).
A failed line is reported as FAIL.
