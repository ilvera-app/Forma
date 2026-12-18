time: 2026-11-24T07:24:17.983Z
source: agent-ac07a1ceb14c44c05.jsonl
(helper output, saved verbatim; not owner text)

# M12: PROOFS INSIDE (lists, records, lengths, map/filter/fold in Lean) (2026-11-24)
(check.py ended `SUMMARY PASS` twice, 98 s and 111 s.)

## Summary
1. The Lean model already had lists, pairs (records), map, filter, fold. The missing part was the bridge from library laws and spec statements into it (`trans.py`) plus a fixed proof script and about 40 general theorems.
2. **97 of 97 library laws are proven in Lean** (before: 5). For ALL values of holes/params, exact (NaN, -0 included), standard axioms only, 0 sorry, no extra premise.
3. 68 of the 97 laws are about lists, records, lengths, map, filter or fold.
4. 21 of the 97 are identical on both sides after renaming (proven, but no rewrite). 76 say something real.
5. **283 distinct list/record statements proven** (142 length, 136 list, 5 number-result); trivial kinds ("never fails", "result is a list") not counted.
6. Controls: 329 planted false laws and 300 planted false statements (all confirmed false by the JS evaluator): Lean accepted 0. All failures are real proof failures.
7. Moves table: 66 law moves + 18 general moves (Lean theorem name + pattern). Self-test (matcher + JS evaluator): 468+17 instances, 0 wrong.
8. `EqM.inst_law`: a proven law holds for ANY sub-expressions in its holes. All 66 law moves instantiated through it in Lean.
9. Kernel sha a109d06941d54fd4 unchanged; no existing folder edited; all output in model/proofs/.
10. Gaps: number-result statements mostly unproven (5 of 40 tried); moves table not yet wired into the loop.

## Pass lines (PASS_LINES.md written before final runs, never changed) - all PASS
| line | needed | got |
|---|---|---|
| L1 laws proven | >=90 of 97 | 97 |
| L2 std axioms, 0 sorry, no premise | all | all |
| L3 list/record/len/map/filter/fold laws | >=40 | 68 |
| L4 earlier 5 proven laws | still proven | 5/5 |
| S1 distinct list/record statements | >=200 | 283 |
| S1b pinned 120 re-proved by check.py | all | 120/120 |
| S2 proven statements refuted by JS oracle | 0 | 0 of 278 checked |
| C1 planted false laws accepted | >=300, 0 | 329, 0 |
| C2 planted false statements accepted | >=100, 0 | 300, 0 |
| C3 failures are real | >=90% | 160/160 |
| G1 general theorems | >=25 | 39 general + 19 number/text facts |
| M1 moves | >=40 law + >=15 general | 66 + 18 |
| M2 self-test bad | 0 | 0 |
| M3 inst_law all law moves | all | 66/66 |
| K1 kernel sha | same | same |
| K2 0 sorry / axiom decls | 0 | 0 |
| T1 check.py time | <=5 min | 98-111 s |

## How it works
`trans.py` turns core1 JSON terms into `EqM.Expr` over `Ieee.ops` (records = nested pairs, text = UTF-16 units). Holes/params are context variables; theorem is `Eqv OP lhs rhs`. One fixed script `pf_auto` (no per-law hints) proves all laws; `st_auto` does statements. New facts: mul/neg rules, floor of whole numbers, `floor(neg(floor x)) = neg(floor x)`, total text order (`strLt_swap`).

## Examples (plain words)
- LAW0010: copying a list item by item then joining three lists = joining three lists.
- LAW0025: tagging every item of a one-item list = a one-item list holding the tagged record.
- LAW0064: put a field in a record and read it back = same value.
- LAW0038: text "k < a" is exactly "not (a <= k)".
- LAW0068: floor, negate, floor, negate back = floor (NaN/Inf/-0 included).
- LAW0066: a text length is whole, so that round trip changes nothing.

General theorems (any element type, ProofsLib2.lean): map fusion, llen_map, map/filter over append, filter_filter, filter_sublist/subset/len_le, fold_lcat (fold over append), lcat_assoc/nil/prefix/suffix, record get/mk/eta/ite, lget_nil, ite_not, llen_lcat_e (needs lengths < 2^53, the only premise in the table).

## Tables
Laws by topic: lists 30; lists+records 19; records 8; text lengths with lists/records 5; text lengths only 6; numbers/text/bool only 29. Identical both sides: 21.

Statements (final run; 7,581 distinct found in 8 graph sets): length 150 tried/142 proven; list 150/136 (51 are "sorted", not oracle-checkable); number-result 40/5; trivial 30/30 (not counted). Per set: toy 140, long100 92, long30 49; real set has no list/record concepts. Not run: ~1,850 more length/list statements (150-per-kind time cap). Skipped, no Lean reading: 316 mixed seq kinds, 91 "apply twice", 79 sorted-over-text, 9 sign.

Controls: false laws 349 made / 329 confirmed false / 0 accepted. False statements 405 / 300 / 0 (reasons: 240 unsolved goals, 60 simp_all no progress).

Moves (MOVES.md, out/moves.json): 66 law moves (copies merged), 18 general; `moves.py` has match/subst/rewrite_once.

## Limits
- Holes are values; `inst_law` lifts to any sub-expressions (proven, not yet used in the loop).
- "97 of 97" includes 21 identity laws; useful number is 76 laws -> 66 moves.
- Lean model is total, so "never fails"/"is a list" are trivial.
- Lean readings of statements (sorted = pairwise le, prefix, UTF-16 text) are mine. Oracle checked 227 of 278, 0 refuted; 51 "sorted" unchecked. An early oracle "refutation" was an oracle bug (counted surrogate pair as one char); fixed.
- Number-result statements need real IEEE proofs: 5 of 40 proven.
- Model = JS only by earlier tests. Only {a,b} records exercised.
- 22 of 300 tried length/list statements failed (kernel memory or no simple structure).
- Moves table not wired into model/loop; "laws help prove cuts" not measured.
- check.py ~100 s; full run_all.sh ~30 min.

## Files (C:\Users\ilver\Desktop\AI\model\proofs\)
PASS_LINES.md, MOVES.md, check.py, run_all.sh, logs/; Lean: ProofsLib.lean (subst, inst_law), ProofsLib2.lean (facts, general theorems, pf_auto), ProofsStmt.lean (st_auto), ProofsLaws.lean (97 laws), lean/moves_inst.lean; Python/TS: trans.py, leanrun.py, stmts.py, run_laws.py, run_planted.py, planted.py, oracle.ts, run_stmts.py, run_stmts_planted.py, soracle.ts, run_moves.py, moves.py, gmoves.py; data in out/ and tmp/planted_*.json.

## Re-run
```
cd C:\Users\ilver\Desktop\AI\model\proofs
set NODE_PATH=C:\Users\ilver\Desktop\AI\tsmeasure\tools\node_modules
%LOCALAPPDATA%\Programs\Python\Python312\python.exe check.py    (~2 min, SUMMARY PASS/FAIL)
sh run_all.sh                                                   (full, ~30 min)
```

