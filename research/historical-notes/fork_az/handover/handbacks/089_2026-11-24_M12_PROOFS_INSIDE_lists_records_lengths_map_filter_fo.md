time: 2026-11-24T07:21:50.558Z
source: agent-ac07a1ceb14c44c05.jsonl
(helper output, saved verbatim; not owner text)

# M12: PROOFS INSIDE (lists, records, lengths, map/filter/fold in Lean) (2026-11-24)
(Written by a helper agent; main session saves it as model/proofs/REPORT.md. check.py ended `SUMMARY PASS` twice in a row, 98 s and 111 s. I read both outputs; the numbers below match them.)

## Summary
1. The Lean model already had lists, pairs (records), map, filter and fold. What was missing was the bridge from the library laws and spec statements into it. I built the bridge (`trans.py`) and a fixed proof script, then added about 40 general list/record theorems.
2. **97 of 97 library laws are now proven in Lean.** Before this step it was 5. Each law holds for ALL values of its holes and params, exact (NaN and -0 included), with standard axioms only, 0 sorry, and no extra premise.
3. 68 of the 97 laws are about lists, records, lengths, map, filter or fold. The rest are numbers, text and booleans.
4. 21 of the 97 laws are the same on both sides once names are renamed (such as "add(add(a,b),c) = add(add(a,b),c)"). They are proven but give no rewrite. 76 laws say something real.
5. **283 distinct statements about list/record concepts are proven** (142 length statements, 136 list statements, 5 number-result statements). They come from the spec concept graphs and are not counted if trivial ("never fails", "result is a list").
6. Must-fail controls: 329 planted FALSE laws and 300 planted FALSE statements, each confirmed false by the JS evaluator. Lean accepted 0 of them. Every failure is a real proof failure, not a typing error.
7. The moves table has 66 law moves (97 laws, copies merged) and 18 general moves. Each is a Lean theorem name plus a pattern. Both sides are checked by a matcher and the JS evaluator on 468+17 random instances, with 0 wrong.
8. Theorem `EqM.inst_law` says a proven law holds for ANY sub-expressions put in its holes. All 66 law moves are instantiated in Lean through it.
9. Kernel sha a109d06941d54fd4 is unchanged. No existing folder was edited. All output is in model/proofs/.
10. Honest gaps: statements about NUMBER results (finite, whole, in a range) are mostly NOT proven (5 of 40 tried). The moves table is not yet wired into the loop. All pass lines pass.

## Pass lines (PASS_LINES.md was written before the final runs and never changed)
| line | needed | got | result |
|---|---|---|---|
| L1 laws proven | >= 90 of 97 | 97 | PASS |
| L2 standard axioms, 0 sorry, no premise | all | all | PASS |
| L3 list/record/length/map/filter/fold laws | >= 40 | 68 | PASS |
| L4 the 5 earlier proven laws | still proven | 5 of 5 | PASS |
| S1 distinct list/record statements proven | >= 200 | 283 | PASS |
| S1b a pinned 120 of them re-proved by check.py | all | 120 of 120 | PASS |
| S2 proven statements never refuted by JS oracle | 0 | 0 of 278 | PASS (see limits) |
| C1 planted false laws accepted | >= 300 planted, 0 accepted | 329, 0 | PASS |
| C2 planted false statements accepted | >= 100 planted, 0 accepted | 300, 0 | PASS |
| C3 failures are real proof failures | >= 90% | 160 of 160 re-run | PASS |
| G1 general theorems in ProofsLib2 | >= 25 | 39 general + 19 number/text facts, axioms checked | PASS |
| M1 moves | >= 40 law + >= 15 general | 66 + 18 | PASS |
| M2 move self-test, 0 bad | 0 | 0 of 485 | PASS |
| M3 `inst_law` for every law move | all | 66 of 66 | PASS |
| K1 kernel sha | a109d06941d54fd4 | same | PASS |
| K2 0 sorry, 0 axiom declarations | 0 | 0 | PASS |
| T1 check.py time | <= 5 min | 98 s and 111 s | PASS |

## How the proofs work
- `trans.py` turns a core1 JSON term (law or concept) into a Lean `EqM.Expr` over the concrete IEEE model `Ieee.ops`.
- Records become nested pairs, and text is UTF-16 code units, as in the existing model.
- A law's holes and params are variables of the context. The theorem is `Eqv OP lhs rhs`, meaning the two sides are equal for every environment.
- One fixed script (`pf_auto`) proves every law. It has no hints per law. It unfolds the model, then tries structure rewrites, then case splits on ifs, matches and booleans, then a few numeric facts.
- New value facts it uses:
  - mul/neg rules, floor of a whole number, and "floor of neg of floor is neg of floor";
  - text order is total (`strLt_swap`), which proves `if lt(k,a)` equals `if le(a,k)` with branches swapped.
- A second script (`st_auto`) does the same for statements (length arithmetic, prefix, sub-list, same items).

## Examples of proven laws, in plain words
| law | plain words |
|---|---|
| LAW0010 `lcat(map(a0, e=>e), lcat(a1,a2)) = lcat(lcat(a0,a1),a2)` | Copying a list item by item, then joining three lists, is the same as joining three lists. |
| LAW0025 `map([a0], e=>{a:k0,b:e}) = [{a:k0,b:a0}]` | Tagging every item of a one-item list gives a one-item list with that tagged record. |
| LAW0064 `{a:k0, b:{a:k1,b:a0}.b}.b = a0` | Putting a field into a record and reading it back returns the same value. |
| LAW0038 `if lt(k0,a0) then a2 else a1 = if le(a0,k0) then a1 else a2` | Text order has no gaps: "k < a" is exactly "not (a <= k)". |
| LAW0068 `neg(floor(neg(floor(a0)))) = floor(a0)` | Rounding down, flipping sign, rounding down, flipping back gives the same whole number (holds for NaN, Inf, -0 too). |
| LAW0066 `neg(floor(neg(slen(a0)))) = slen(a0)` | A text length is a whole number, so that round trip changes nothing. |
| LAW0022 `lget([a0], k0, a0) = {a:k0,b:a0}.b` | Looking up any index in a one-item list that has the item as default gives that item. |

General theorems (generic over the element type, in `ProofsLib2.lean`):
- Map: `map_map_e` (fusion), `llen_map_e` (length unchanged), `map_lcat_e`.
- Filter: `filter_filter_e`, `filter_lcat`, `filter_sublist`, `filter_subset`, `filter_len_le`.
- Fold: `fold_lcat` (fold over append), `fold_nil`.
- Join: `lcat_assoc`, `lcat_nil_l/r`, `lcat_prefix`, `lcat_suffix`, `lcat_len_nat`.
- Records: `getA_mkRec`, `getB_mkRec`, `mkRec_eta`, `mkRec_ite`.
- Others: `lget_nil`, `ite_not`, `llen_lcat_e` (needs lengths below 2^53, the one premise in the table).

## Tables
**Laws (97), by what they are about**

| about | laws |
|---|---|
| lists | 30 |
| lists and records | 19 |
| records | 8 |
| text lengths (with lists or records) | 5 |
| text lengths only | 6 |
| numbers/text/bool only | 29 |
| of which identical on both sides | 21 |

**Statements (final run, 7,581 distinct statements found in 8 graph sets)**

| kind | tried | proven |
|---|---|---|
| length statements (`len(result) = 2`, `>=`, `<=`, `= len(input)+k`) | 150 | 142 |
| list statements (prefix, sub-list, same items, sorted) | 150 | 136 |
| number-result (finite, whole, range, one-of, `= input*2`) | 40 | 5 |
| trivial (never fails, result is a list) | 30 | 30 (not counted) |

- The list statements include 51 "sorted" ones, which the JS oracle cannot check (not in its subset).
- Proven statements per graph set: toy 140, long100 92, long30 49. The real-function set has no list/record concepts.
- Another 1,582 + 422 length and list statements exist that I did not run, because of the 150-per-kind cap. Statements with no Lean reading were skipped (316 with text or list kinds mixed, 91 "apply twice", 79 "sorted" over text, 9 sign).

**Controls**

| control | made | confirmed false | accepted by Lean |
|---|---|---|---|
| false laws (mutations of the 97 laws plus 16 classic false laws; 1 hand law turned out true and was dropped) | 349 | 329 | 0 |
| false statements (length constant +/-1, `>=` to `<`, prefix with swapped sides, ...) | 405 | 300 | 0 |

- The statement-control failure reasons: 240 `unsolved goals`, 60 `simp_all made no progress`.
- The laws were also run once earlier in this build with an early, weaker proof script; the final script is the one reported.

**Moves table** (`MOVES.md`, `out/moves.json`)
- 66 law moves from the 97 laws, with copies merged up to renaming; direction is chosen by size.
- 18 general moves. Hole `f0` stands for a lambda body that may use the bound variable. `*` means any element type.
- `moves.py` has `match`, `subst` and `rewrite_once`, which the loop can call.
- Self-test: holes get random typed expressions, the matcher rewrites, and the JS evaluator compares before and after.
- Result: 468 law instances and 17 general instances, 0 wrong.

## Limits (what this does NOT show)
- A law's holes are VALUES (variables of the context). `inst_law` lifts that to any sub-expressions. It is proven for substitution, but I did not run it inside the loop.
- 21 of the 97 laws are identities after renaming. "97 of 97" counts them. The useful number is 76 laws, which gave 66 moves.
- The Lean model is total, so "never fails" and "result is a list" are trivial there. They are not counted.
- The Lean statement of each spec statement is MY reading of the spec terms. Examples: `sorted` is pairwise `le`; `prefix` is `List.IsPrefix`; text is UTF-16 units.
- The JS oracle checked the readings. Of 278 proven length/list statements, 227 were checked and none refuted; 51 are "sorted" and are unchecked.
- A first oracle run "refuted" 1 statement. That was an oracle bug: it counted a surrogate pair as one letter, so I fixed it to count UTF-16 units. After the fix: 0 refuted.
- Statements about NUMBER results are mostly unproven (5 of 40 tried). They need real IEEE proofs, not structure. Statements about lengths below 2^53 need no premise except the one general move `llen_lcat_e`.
- Model = JS only by the earlier tests (300,000 hardware-float checks). Nothing here proves that link.
- Only 2-field records occur in the library. The translator handles n fields as nested pairs, but only {a,b} was exercised.
- The 150-per-kind cap on statements is a time cap, not a limit of the prover. 22 of 300 tried length/list statements failed (heavy kernel memory or no simple structure).
- The moves table is not wired into model/loop. "Laws help prove cuts" (the old line U6) is not measured here.
- Timing: check.py takes 98-111 s on this PC. The full `run_all.sh` takes about 30 min.

## Files (all in C:\Users\ilver\Desktop\AI\model\proofs\)
- `PASS_LINES.md`, `MOVES.md`, `check.py`, `run_all.sh`, `logs/`.
- Lean:
  - `ProofsLib.lean`: substitution `Expr.subst` and `inst_law`.
  - `ProofsLib2.lean`: value facts, the general theorems, the `pf_auto` script.
  - `ProofsStmt.lean`: the `st_auto` script.
  - `ProofsLaws.lean`: the 97 proven laws, with `#print axioms`.
  - `lean/moves_inst.lean`: the 66 instance checks.
- Python/TS:
  - `trans.py`, `leanrun.py`, `stmts.py`.
  - `run_laws.py`, `run_planted.py`, `planted.py`, `oracle.ts`.
  - `run_stmts.py`, `run_stmts_planted.py`, `soracle.ts`.
  - `run_moves.py`, `moves.py`, `gmoves.py`.
- Data: `out/laws_m12.json`, `out/stmts_final.json`, `out/planted_final.json`, `out/stmts_planted_final.json`, `out/moves.json`, `tmp/planted_in.json`, `tmp/planted_oracle.json`.

## Re-run
Needs lean 4.36 and node 24. It reads the .olean files of work/equiv_lean, ieee_lean, equiv_close, rules1 and cert1 and does not change them.
```
cd C:\Users\ilver\Desktop\AI\model\proofs
set NODE_PATH=C:\Users\ilver\Desktop\AI\tsmeasure\tools\node_modules
%LOCALAPPDATA%\Programs\Python\Python312\python.exe check.py     (about 2 min, prints SUMMARY PASS/FAIL)
sh run_all.sh                                                    (full re-run, about 30 min)
```

