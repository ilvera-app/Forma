time: 2026-11-23T01:46:36.859Z
source: agent-a8502c0ee38b99042.jsonl
(helper output, saved verbatim; not owner text)

# equiv1 report: a sound equivalence prover for pure core1 programs

All files are in C:\Users\ilver\Desktop\AI\toyworld\equiv1\. I only wrote there; core1 and the other folders were imported, not edited. No installs, no GPU, no network. Everything ran in about 6 minutes of wall time. One slip: for a short time 4 node processes ran together (the limit was 3). All have ended.

## 10-line summary
1. The prover rewrites both programs with 61 rules that are true under exact JS semantics (-0, NaN, Infinity included). It pulls every `if` up into a decision tree and rebuilds it over a fixed atom order (a Shannon expansion).
2. Equal normal forms give PROVEN-EQUAL. Otherwise it searches for a concrete input where the programs differ, checked by both core1 evaluators (A and B). That gives PROVEN-DIFFERENT. If it finds neither, the answer is UNKNOWN.
3. All 61 rules pass random tests in both evaluators (0 fails, 4.6 million instances total). 7 of 7 planted wrong rules (add(x,0)=x, x-x=0, x===x true, lt as not-le, x*0=0, add associativity, cat commutativity) were caught and removed.
4. RIGHT builds (530 pairs: seeds 2, 3 and 4 with Q6, plus split1 final_hid): 84.3% PROVEN-EQUAL (447), 0% PROVEN-DIFFERENT, 15.7% UNKNOWN (83).
5. WRONG builds (194 unique, from core1, core1_fix, core1_fix2 and split1): 0 PROVEN-EQUAL, 194 PROVEN-DIFFERENT, 0 UNKNOWN. Each has a concrete witness input. The known control-character cases (`lt(s," ")`, witness "\u001f") and the -0 cases are among them.
6. 1,000 mutants of right builds: 0 false PROVEN-EQUAL. 957 PROVEN-DIFFERENT, 27 UNKNOWN, 16 PROVEN-EQUAL. I read all 16 and they are truly equivalent (e.g. `slice(s,0,3)` vs `slice(s,0.5,3)`, `and(eq(0.5,x),eq(x,x))` vs `eq(0.5,x)`). No differing input turned up in about 30,000 inputs each.
7. All 8 pass lines (P1 to P8) PASS. They were written before the final run and not changed.
8. TESTED: the rules, the fuzz of the normaliser, and the re-check of every PROVEN-EQUAL. PROPOSAL / not done: proving the rules in Lean (see Limits).
9. The 84.3% is a development number. I added 9 rules after looking at the UNKNOWN cases of these same pairs (the first full run, before them, gave 80.6%). It needs a fresh seed.
10. This turns the final check into a proof (up to the tested rules) for 84% of builds. The rest still need testing, and no wrong build ever got through.

## How it works
- **Prepare:** the parser reads the printed `show` form of built programs back into expressions (0 of 724 unparseable). Types are checked, `let` is inlined, and lambda variables are named by depth (`@0`, `@1`).
- **Normalise:** rewrite rules run bottom-up.
- **Lift the ifs:** all core1 operations are pure and total, so `op(if(c,a,b),y) = if(c,op(a,y),op(b,y))`. A lambda body only lifts a condition that does not mention its own variables. and/or/not/le/bool-eq become ifs.
- **Rebuild the tree:** Shannon expansion over atoms in a fixed order, merging branches with equal leaves. Booleans are finite, so this part is an exhaustive proof.
- **Facts used on a path (all true in JS):**
  - lt, lt-reversed and eq of the same operands exclude each other.
  - For strings, exactly one of the three holds. For numbers the same holds when neither side is NaN.
  - Comparisons with NaN are false.
  - `var === literal` lets the variable be replaced by the literal (not for 0, because of -0).
  - `slen(s)===0` means `s===""`.
  - `llen(l)===0` means `l===[]`.
  - A bool variable can be replaced by its assumed value.
- **Compare:** the two canonical forms are compared as text keys.
- **Witness search:** inputs from the project's own edge sets (q1, judgeEdges, judge3) for both programs, plus 3,000 random. A witness counts only if evaluator A and evaluator B both show the same difference.
- **Budget:** a step budget gives UNKNOWN if a program is too big.

## The rules (61; each tested, 7,000 to 130,000 instances each; full text in results/rule_tests.txt)
- **Folding and booleans:**
  - fold_const: all-literal node is computed by the evaluator.
  - not_def, and_def, or_def: written as `if` (both sides are pure and total).
  - le_def: `a<=b` is `a<b` or `a===b`.
  - eq_bool_def: `a===b` on booleans is `if(a,b,not b)`.
- **If:**
  - if_const: constant condition picks a branch.
  - if_same: `if(c,a,a)=a`.
  - if_if: `if(if(a,b,c),x,y)` is split over a.
  - lift_if: `op(if(c,a,b))` becomes `if(c,op(a),op(b))`.
- **Numbers:**
  - comm: add and mul are commutative in IEEE.
  - mul_one: `x*1=x`.
  - mul_negone: `x*-1=-x`.
  - neg_neg: `-(-x)=x`.
  - add_negzero: `x+(-0)=x`. Note x+0 is NOT x.
  - sub_zero: `x-(+0)=x`.
  - add_to_sub: `x+(-y)=x-y`.
  - div_one, div_negone.
  - neg_out_mul, neg_out_div: a minus sign moves outside.
  - add_self: `x+x=2*x`.
  - sub_lit: `a-c=a+(-c)`.
  - floor_floor.
  - floor_int: floor of slen, llen or sindex is a no-op.
- **Comparisons:**
  - lt_self: `x<x` is false.
  - eq_self_str: `s===s` is true for strings only.
  - cmp_nan: any comparison with a NaN literal is false.
  - eq_sort: eq is symmetric.
  - lt_neg, eq_neg: `-a<-b` is `b<a`.
  - nn_lt_lit, nn_lt_lit_rev, nn_eq_lit: slen/llen are whole numbers >= 0 (so `llen<0.5` is `llen===0`).
- **Strings:**
  - cat_empty, cat_assoc, cat_lits.
  - slen_cat: `slen(cat(a,b))` is the sum.
  - sindex_self: `s.indexOf(s)=0` and `s.indexOf("")=0`.
  - slice_same: `slice(s,i,i)=""`.
  - slice_full.
  - slice_lit, sat_lit: a literal index is truncated first.
  - sat_empty.
- **Lists, records, folds:**
  - get_rec.
  - llen_list, llen_lcat, llen_map.
  - lget_lit, lget_badidx: a literal index that is negative or fractional gives the default.
  - lcat_empty, lcat_lists, lcat_assoc.
  - map_id, map_unroll (up to 6 elements), map_lcat, map_map.
  - filter_const, filter_filter.
  - fold_empty_acc (unroll up to 4 elements).
  - fold_const_body.
- **Planted wrong rules (control, all caught):**
  - add_zero fails at x=-0 (0 vs -0).
  - sub_self fails at NaN.
  - eq_self_num fails at NaN.
  - lt_as_not_le fails with NaN.
  - mul_zero fails at NaN and -0.
  - add_assoc fails at 2^53 sums.
  - cat_comm fails.
  - With add_zero and mul_zero switched ON inside the prover, the fuzz found 11 mismatches in 3,000 programs. With the real rules it found 0.

## Tables
| set | n | PROVEN-EQUAL | PROVEN-DIFFERENT | UNKNOWN | identical text |
|---|---|---|---|---|---|
| s2b (seed 2, Q6) | 128 | 114 (89.1%) | 0 | 14 (10.9%) | 27 |
| s3 (seed 3, Q6) | 127 | 100 (78.7%) | 0 | 27 (21.3%) | 24 |
| s4 (seed 4, Q6) | 130 | 107 (82.3%) | 0 | 23 (17.7%) | 26 |
| split1 final_hid | 145 | 126 (86.9%) | 0 | 19 (13.1%) | 43 |
| ALL right | 530 | 447 (84.3%) | 0 | 83 (15.7%) | 120 |

327 of the 447 PROVEN-EQUAL pairs have different text for hidden and built. Time per pair: mean 33 ms, max 157 ms.

| wrong source | n | PROVEN-EQUAL | PROVEN-DIFFERENT | UNKNOWN |
|---|---|---|---|---|
| core1_fix | 56 | 0 | 56 | 0 |
| core1_fix2 | 1 | 0 | 1 | 0 |
| split1 | 1 | 0 | 1 | 0 |
| core1 (old formats) | 136 | 0 | 136 | 0 |

core1_fix2 and split1 show few unique wrong pairs because most of their wrong rows are duplicates of the core1_fix ones. 9 of the 194 witnesses involve -0.

| mutants | count |
|---|---|
| total | 1000 |
| PROVEN-DIFFERENT (witness checked in both evaluators) | 957 |
| UNKNOWN | 27 |
| PROVEN-EQUAL (all true equivalents) | 16 |
| false PROVEN-EQUAL | 0 |

## Examples
**PROVEN-EQUAL (different text):**
- `if(lt(0,slen(s)), s, cat(s,s))` equals `s`.
- `{a: llen(lcat(l,l)), b:""}` equals `{a: mul(2,llen(l)), b:""}`.
- `lget([],-1,r)` equals `r`.
- `if(not(lt(x,x)), {a:neg(x),b:"-"}, {a:x,b:"-"})` equals `{a:neg(x),b:"-"}`.

**PROVEN-DIFFERENT (wrong builds, witness):**
- `eq(sat(s,3), cat(s,s))` vs built `lt(s," ")`, at s="\u001f".
- `{a:div(mod(n,n),n), b:cat(sat(s,n),"-")}.b` vs `if(lt(s," "),"-",cat(sat(s,n),"-"))`, at s="\u001f", n=NaN.
- `and(le(n,sindex("a",s)), eq({a:n,b:s}.a, n))` vs `le(n,sindex("",s))`, at s="a", n=-0.
- `eq(n,n)` vs `true`, at n=NaN.

**UNKNOWN (really equal, not proven):**
- `slice(slice(s,-1,2), -llen(l), 3)` equals `slice(s,-1,2)`. Needs length reasoning.
- `lget(l,1,{..}).b` vs `lget(map(l,el=>el.b),1," ")`.
- `le(neg(n), floor(floor(n)))` vs `le(0,n)`. Needs number intervals.
- `not(lt({a:10,b:t}.b, s))` vs `le(s,t)`.
- `mul(floor(sindex(s,s)), n)` vs `mod(floor(n),1)`. Both are 0, -0 or NaN; this needs a lemma about doubles.
- `add(0, add(n,n))` vs `add(n, add(n,0))`.

## Pass lines (PASS_LINES.md, written before the final run)
| line | result |
|---|---|
| P1 0 PROVEN-EQUAL on wrong builds | PASS (0 of 194) |
| P2 0 false PROVEN-EQUAL on 1,000 mutants | PASS (0; 16 equal mutants read by hand, all really equivalent) |
| P3 PROVEN-EQUAL on at least 50% of right builds | PASS (84.3%) |
| P4 all rules pass; planted control caught | PASS (61 of 61 rules, 7 of 7 planted) |
| P5 every PROVEN-DIFFERENT witness confirmed by both evaluators | PASS (194 of 194 wrong builds + 957 of 957 mutants) |
| P6 normaliser fuzz, 0 mismatches | PASS (5,000 programs x 200 inputs in evaluator A; 600 x 60 in A and B) |
| P7 re-check every PROVEN-EQUAL on 3,000+ fresh inputs | PASS (447 of 447 clean) |
| P8 wall time under 30 minutes | PASS |

## TESTED vs PROPOSAL
- TESTED: every rule (random values including all IEEE edge values, two evaluators); the whole normaliser (fuzz); every PROVEN-EQUAL (re-check); every witness (two evaluators); the controls (planted wrong rules, mutants, known wrong builds).
- PROPOSAL (not done): proving the rules in Lean. A later step is to prove each rewrite rule in Lean. Then PROVEN-EQUAL would be a real proof and not "tests on the rules".
- PROPOSAL: a fresh seed to measure the true PROVEN-EQUAL rate.

## Limits (plain)
- The rules are tested, not proven. A wrong rule could hide in a case the random values missed. This is why the Lean step matters. The re-check and fuzz reduce that risk but do not remove it.
- The meaning is "core1's JS meaning as the two evaluators compute it". Memory and string-length-limit errors are ignored (all operations are treated as total).
- The 84.3% was tuned on these same pairs (9 rules added after looking at UNKNOWNs), so use it as a development number.
- UNKNOWN is honest. It means "no proof found". It never means "different". 15.7% of right builds are UNKNOWN. They need number-interval and length reasoning, or deeper facts about doubles.
- PROVEN-DIFFERENT comes from test inputs, so it only claims "different" when it has a real witness. It cannot say "equal" and never did on any wrong build or mutant.
- Mutants come from the same right builds. A true equivalent mutant can be PROVEN-EQUAL (16 were, correctly).
- The extra-atom splitting for var===literal is only done at the top level, not inside lambda bodies. This is an incompleteness, not an unsoundness.

## Files and re-run (all in C:\Users\ilver\Desktop\AI\toyworld\equiv1\)
- PASS_LINES.md: the lines.
- lib.ts: parser, typing, 61 rules, lifting, decision tree, prover.
- witness.ts: witness search.
- pairs.ts: collects pairs.
- run_pairs.ts: runs the pairs.
- test_rules.ts: rule tests, planted control, fuzz.
- mutants.ts: mutant control.
- summarize.js: tables.
- add_rules.js: one-off script that inserted the 9 later rules into lib.ts (already applied).
- results/: rule_tests.txt, summary.txt, right_*.jsonl, wrong_0.jsonl, mutants_*.jsonl, *.used.json (rule use counts).

Re-run (node 24; use at most 3 processes at once):
```
cd C:\Users\ilver\Desktop\AI\toyworld\equiv1
node test_rules.ts
node run_pairs.ts right 0 3   (and 1 3, 2 3)
node run_pairs.ts wrong 0 1
node mutants.ts 0 3 1000   (and 1 3, 2 3)
node summarize.js
```

