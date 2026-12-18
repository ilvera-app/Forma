# equiv1: a sound equivalence prover for pure core1 programs (2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. Rewrites both programs with 61 rules true under exact JS semantics (-0, NaN, Infinity), lifts every `if` into a decision tree over a fixed atom order (Shannon expansion).
2. Equal normal forms -> PROVEN-EQUAL. Else search for an input where they differ, confirmed by both core1 evaluators -> PROVEN-DIFFERENT. Else UNKNOWN.
3. All 61 rules pass random tests in both evaluators (0 fails, 4.6 million instances). 7 of 7 planted wrong rules (add(x,0)=x, x-x=0, x===x true, lt as not-le, x*0=0, add associativity, cat commutativity) caught and removed.
4. RIGHT builds (530 pairs: core1_fix2 seeds 2, 3, 4 Q6 + split1 final_hid): 84.3% PROVEN-EQUAL (447), 0% PROVEN-DIFFERENT, 15.7% UNKNOWN.
5. WRONG builds (194 unique, from core1, core1_fix, core1_fix2, split1): 0 PROVEN-EQUAL, 194 PROVEN-DIFFERENT (each with a concrete witness), 0 UNKNOWN.
6. 1,000 mutants of right builds: 0 false PROVEN-EQUAL (957 PROVEN-DIFFERENT, 27 UNKNOWN, 16 PROVEN-EQUAL that are truly equivalent, read by hand).
7. All 8 pass lines PASS (written before the final run).
8. TESTED: rules, normaliser fuzz, re-check of every PROVEN-EQUAL. NOT done: proving the rules in Lean.
9. 84.3% is a DEVELOPMENT number: 9 rules added after looking at UNKNOWNs of these same pairs (first run 80.6%). Needs a fresh seed.
10. The final check becomes a proof (up to the tested rules) for 84% of builds; the rest still need testing; no wrong build got through.

## How it works
Parse built programs (0 of 724 unparseable); type-check; inline let; name lambda variables by depth. Rewrite bottom-up. Lift ifs (all core1 ops pure and total). Shannon expansion over atoms, merge equal leaves (booleans finite: exhaustive). Path facts (all true in JS): lt / lt-reversed / eq of the same operands exclude each other; for strings exactly one holds, for numbers when neither is NaN; comparisons with NaN false; var === literal substitutes (not for 0, because of -0); slen(s)===0 means s===""; llen(l)===0 means l===[]; bool variable replaced by its assumed value. Compare canonical forms as text. Witness search from q1, judgeEdges, judge3 + 3,000 random, counted only if both evaluators agree. Step budget -> UNKNOWN.

## Rules (61; full text in results/rule_tests.txt)
Folding/booleans: fold_const, not_def, and_def, or_def, le_def, eq_bool_def. If: if_const, if_same, if_if, lift_if. Numbers: comm (add, mul), mul_one, mul_negone, neg_neg, add_negzero (x+(-0)=x; x+0 is NOT x), sub_zero, add_to_sub, div_one, div_negone, neg_out_mul, neg_out_div, add_self (x+x=2*x), sub_lit, floor_floor, floor_int. Comparisons: lt_self, eq_self_str (strings only), cmp_nan, eq_sort, lt_neg, eq_neg, nn_lt_lit, nn_lt_lit_rev, nn_eq_lit. Strings: cat_empty, cat_assoc, cat_lits, slen_cat, sindex_self, slice_same, slice_full, slice_lit, sat_lit, sat_empty. Lists/records/folds: get_rec, llen_list, llen_lcat, llen_map, lget_lit, lget_badidx, lcat_empty, lcat_lists, lcat_assoc, map_id, map_unroll (<= 6), map_lcat, map_map, filter_const, filter_filter, fold_empty_acc (<= 4), fold_const_body.
Planted wrong (caught): add_zero (-0), sub_self (NaN), eq_self_num (NaN), lt_as_not_le (NaN), mul_zero (NaN, -0), add_assoc (2^53), cat_comm. With add_zero and mul_zero switched ON inside the prover, the fuzz found 11 mismatches in 3,000 programs; with the real rules 0.

## Tables
| set | n | PROVEN-EQUAL | PROVEN-DIFFERENT | UNKNOWN | identical text |
|---|---|---|---|---|---|
| s2b (seed 2, Q6) | 128 | 114 (89.1%) | 0 | 14 | 27 |
| s3 (seed 3, Q6) | 127 | 100 (78.7%) | 0 | 27 | 24 |
| s4 (seed 4, Q6) | 130 | 107 (82.3%) | 0 | 23 | 26 |
| split1 final_hid | 145 | 126 (86.9%) | 0 | 19 | 43 |
| ALL right | 530 | 447 (84.3%) | 0 | 83 (15.7%) | 120 |
327 of 447 PROVEN-EQUAL pairs have different text. Mean 33 ms per pair, max 157 ms.
Wrong: core1_fix 56/56 PROVEN-DIFFERENT; core1_fix2 1/1; split1 1/1; core1 old formats 136/136. 9 of 194 witnesses involve -0.
Mutants: 1000 = 957 PROVEN-DIFFERENT + 27 UNKNOWN + 16 PROVEN-EQUAL (all true equivalents); 0 false PROVEN-EQUAL.

## Examples
PROVEN-EQUAL: `if(lt(0,slen(s)), s, cat(s,s))` = `s`; `{a: llen(lcat(l,l)), b:""}` = `{a: mul(2,llen(l)), b:""}`; `lget([],-1,r)` = `r`.
PROVEN-DIFFERENT: `eq(sat(s,3), cat(s,s))` vs `lt(s," ")` at s="\u001f"; `eq(n,n)` vs `true` at n=NaN; one at n=-0.
UNKNOWN (really equal): `slice(slice(s,-1,2), -llen(l), 3)` vs `slice(s,-1,2)` (length reasoning); `le(neg(n), floor(floor(n)))` vs `le(0,n)` (number intervals); `add(0, add(n,n))` vs `add(n, add(n,0))`.

## Pass lines (all PASS)
P1 0 PROVEN-EQUAL on wrong builds; P2 0 false PROVEN-EQUAL on mutants; P3 PROVEN-EQUAL >= 50% of right builds (84.3%); P4 rules pass, planted caught; P5 every witness confirmed by both evaluators; P6 normaliser fuzz 0 mismatches; P7 every PROVEN-EQUAL re-checked on 3,000+ fresh inputs (447/447 clean); P8 time.

## TESTED vs PROPOSAL
TESTED: every rule, the normaliser (fuzz), every PROVEN-EQUAL (re-check), every witness, the controls.
PROPOSAL: prove each rewrite rule in Lean (then PROVEN-EQUAL is a real proof, not "tests on the rules"); a fresh seed for the true rate.

## Limits
Rules tested, not proven. Meaning = core1's JS meaning per the two evaluators; memory/string-length errors ignored. 84.3% tuned on these pairs. UNKNOWN never means "different". var===literal splitting only at top level (incomplete, not unsound). 4 processes briefly (limit 3).

## Files and re-run (toyworld/equiv1/)
PASS_LINES.md, lib.ts, witness.ts, pairs.ts, run_pairs.ts, test_rules.ts, mutants.ts, summarize.js, add_rules.js, results/.
`node test_rules.ts`; `node run_pairs.ts right 0 3` (and 1 3, 2 3); `node run_pairs.ts wrong 0 1`; `node mutants.ts 0 3 1000` (and 1 3, 2 3); `node summarize.js`.
