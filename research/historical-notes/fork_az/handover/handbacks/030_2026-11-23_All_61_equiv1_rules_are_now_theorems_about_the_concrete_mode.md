time: 2026-11-23T02:53:42.053Z
source: agent-a0a7df84d2e883b9f.jsonl
(helper output, saved verbatim; not owner text)

All 61 equiv1 rules are now theorems about the concrete model Ieee.ops, with no F_ hypothesis left. `check.py` run with the real Python: SUMMARY PASS in 14 s. Nothing outside work/equiv_close was edited, and I copied nothing: the old .olean files are imported through LEAN_PATH.

SUMMARY
1. 61 of 61 rules have a theorem `EqClose.rule_<name>` at Ieee.ops. Check.py grep'd all 61 printed statements for F_, G_ and S_ names and found none.
2. 8 rules need the Small premise (lengths < 2^53): slen_cat, llen_lcat, nn_lt_lit (the `inf` and `one` forms), nn_lt_lit_rev (the `zero` form), nn_eq_lit (the `inf` form), slice_full (the two `len` forms) and fold_const_body. Check.py's automatic flag shows only 4 of these, because the nn rules hide the bound inside the `LenSmall` definition.
3. sat_lit needs no Small. It now uses S_satNegTrunc, so the false F_satNeg is gone.
4. Small is a predicate on values (`SmallV`) and on environments (`SmallEnv`). Every string and every list, recursively, has length < 2^53.
5. Eval does NOT preserve Small for every idea, and the model cannot make it. `cat_can_grow` proves a Small string can double past 2^53. The fix is that each rule carries the premise on exactly the value it needs, for example "the result of the cat is < 2^53". In real JS that is the same as "no RangeError".
6. I did prove preservation for the ideas that cannot grow a value: var, ite, slice, sat, filter, map length, lget, getA, getB, mkRec. For cat and lcat the lemma `small_cat_iff` says Small holds exactly when the sum is < 2^53.
7. Audit: 100 theorems, 0 errors, 0 sorry, 0 axiom declarations, 100 of 100 axiom prints standard. Kernel sha is a109d06941d54fd4, unchanged.
8. 12 of 12 must-fail controls fail, with 0 errors outside the blocks.
9. Remaining premises in the rule statements are only side conditions on a literal `c` or index `x`, as in the rules themselves. Examples: `le c zero = true`, `lt c zero = true`, `eq (floor c) c = false`, and `toNat? x = some k`.

RULE TABLE
Every theorem below is `EqClose.rule_<name>`. "none" means the statement has no premise except an ordinary side condition on a literal. The facts it uses come from the proven `Ieee.f_*` / `Ieee.g_*` / `Ieee.s_*`.
- Outright, generic in O (Eqv at Ieee.ops, none): fold_const, not_def, and_def, or_def, eq_bool_def, if_const, if_same, if_if, eq_self_str, cat_empty, cat_assoc, cat_lits, slice_same, sat_empty, get_rec, llen_list, llen_map, lcat_empty, lcat_lists, lcat_assoc, map_id, map_unroll, map_lcat, map_map, filter_const, filter_filter, fold_empty_acc (includes fold_unroll, any length).
- lift_if: `rule_lift_if` states 4 representatives. The 60 `EqM.lift_*` theorems have no hypothesis and quantify over every O. Check.py elaborates all 60 at Ieee.ops (60 of 60 OK). I did not write out a theorem statement for each of the 60.
- lget_lit and lget_badidx: none, apart from the literal side condition on x.
- Need a proven F fact, premise none: le_def, lt_self, eq_sort, comm, mul_one, mul_negone, neg_neg, add_negzero, sub_zero, add_to_sub, div_one, div_negone, neg_out_mul, neg_out_div, floor_floor, floor_int, cmp_nan, lt_neg, eq_neg, add_self, sub_lit, sindex_self, slice_lit, sat_lit (with S_satNegTrunc).
- nn_lt_lit: the nonpos and ceil forms need no Small. The `inf` and `one` forms need Small (`EqvW OP (LenSmall OP e)`).
- nn_lt_lit_rev: the neg, inf and floor forms need no Small. The `zero` form needs Small.
- nn_eq_lit: the nonwhole, neg and nzero forms need no Small. The `inf` form needs Small.
- slen_cat and llen_lcat: Small (the cat or lcat result length < 2^53).
- slice_full: the inf forms need no Small. The `len` forms need Small (the string length < 2^53).
- fold_const_body: Small (the list length < 2^53).
- To discharge LenSmall for a concrete length: `lenSmall_slen` and `lenSmall_llen` need the string or list length < 2^53. `lenSmall_of_small_str` and `lenSmall_of_small_list` take SmallV.
- For the rules that need no Small, the nn rules take `IsLen e` (the program is an slen or llen). That is a syntactic side condition, not a fact about numbers.

WHAT REMAINS UNPROVEN
- The prover's TypeScript code (lib.ts): firing order, termination, and whether its literal tests imply the side conditions.
- Let-inlining by substitution, parsing and typing, and the path-fact deduction. Only the generic Shannon and congruence lemmas are proven.
- The model equals JS only by tests (the hardware-Float test of the ieee_lean model, 300,000 checks). `toNat?`, `satIdx`, `cut`, mod and strLt are the helper's reading of core1. mod, toNat?, satIdx and cut were not covered by the float test.
- The Small premise is an assumption about the program being run: no step ever builds a string or list of 2^53 or more. JS enforces it by throwing, but the Lean model does not track that.
- There is no mod rule, and memory errors are not modelled.

FILES (all in C:\Users\ilver\Desktop\AI\work\equiv_close)
- EqClose.lean: SmallV, SmallEnv, the preservation lemmas, `cat_can_grow`.
- EqClose2.lean: `EqvW`, `LenSmall`, `IsLen`, and the 8 corrected rules. They are proved for a general number type from the corrected fact as a premise, then instantiated at Ieee.ops with the proven g_* facts.
- EqTable.lean: the 61 `rule_*` theorems.
- CtlClose.lean: the controls.
- check.py: the check script. It generates `CheckClose.lean`.

CONTROLS (12 blocks, all fail)
- Wrong statements: x+0=x, x*0=0, x===x for numbers, a-b=b-a, a fold with constant body returning the body.
- Unbounded versions without Small: slen_cat (missing fact; and with g_ofNatAdd where the unbounded fact is needed), nn_lt_lit_one, nn_lt_lit_inf, slice_full_len.
- sat_lit with a literal that is only negative before truncation.
- "Small is kept by cat", which Lean refuses.

HOW IT BUILT
`simp` on `eval` with the concrete Ieee.ops hung for minutes. I proved the Small-dependent rules generically and instantiated them, which compiles in seconds.

RE-RUN
`"%LOCALAPPDATA%\Programs\Python\Python312\python.exe" work\equiv_close\check.py`
