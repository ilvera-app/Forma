time: 2026-11-23T18:19:15.839Z
source: agent-a6d020ab78b0cb148.jsonl
(helper output, saved verbatim; not owner text)

# equiv2: more rules, a fresh-seed test, and certificates for (almost) every proof (2026-11-23)

(Main session: please save this as work/equiv2/REPORT.md. PASS_LINES.md is unchanged. I also wrote work/equiv2/PASS_RESULT.md and check.py with check.log.)

## Summary
1. Fresh seed 6 (not looked at before the final run): the old 61-rule prover proves 109 of 128 right builds (85.2%). The new one proves 115 (89.8%). Seed 5: 82.1% before, 84.6% after. So the old 84.3% was a little tuned, not a lot.
2. Old set (530 right builds): 447 (84.3%) became 464 (87.5%). This came from 6 new rules plus a stronger "trichotomy" step in the decision-tree part.
3. The 92% goal is NOT reached. Seed 6 = 89.8% (pass line P3 FAIL). Old set = 87.5% (P4 FAIL). 0 right builds were proven different.
4. Never a false "equal". All 194 old wrong builds are PROVEN-DIFFERENT. Of 1000 new mutants, 0 are false equal (the 19 that came out equal were read by hand: truly equal).
5. The new rules and path facts are Lean theorems at the concrete IEEE model (Ieee.ops): 57 theorems, 0 sorry, 0 axiom declarations, standard axioms only. 12 must-fail controls all fail.
6. Certificates: Lean accepts 682 of 683 PROVEN-EQUAL pairs (99.85%). Before it was 419 of 447. The 26 gaps and the 2 path-fact rejects are closed. Not accepted: f6#104.
7. 17 certificates carry an explicit premise "string/list lengths below 2^53" in their statement (the Small rules). It is stated plainly in each file.
8. The new fuzz found a real bug. Substitution in the prover could capture a lambda variable once fresh binder names are used. Fixed with capture-avoiding substitution. The old equiv1 code was clean on 15,000 fuzz programs.
9. check.py runs in 2 min 16 s and prints SUMMARY PASS. It re-checks the files and a quick sample. It does not claim the pass lines are met (P3 and P4 are not).
10. Not done: proofs of the prover code itself. The 96 unknown pairs are still open. Each was tested with 150,000 random inputs (old + seed 5, before the final rules): 0 differences, so they look truly equal.

## Tables
Right builds (judge found no difference)

| set | n | PROVEN-EQUAL now | PROVEN-DIFFERENT | UNKNOWN | old 61-rule prover |
|---|---|---|---|---|---|
| old (s2b, s3, s4, split1) | 530 | 464 (87.5%) | 0 | 66 | 447 (84.3%) |
| seed 5 (new builds; became a dev set) | 123 | 104 (84.6%) | 0 | 19 | 101 (82.1%) |
| seed 6 (fresh, measured once at the end) | 128 | 115 (89.8%) | 0 | 13 | 109 (85.2%) |

Wrong builds

| set | n | PROVEN-EQUAL | PROVEN-DIFFERENT | UNKNOWN |
|---|---|---|---|---|
| old | 194 | 0 | 194 | 0 |
| seed 5, seed 6 | 0 | - | - | - (the builder made no wrong build in these seeds) |

- Mutants: 1000 new (seed 9090) = 960 PROVEN-DIFFERENT, 21 UNKNOWN, 19 PROVEN-EQUAL (all truly equal), 0 false equal.
- Every PROVEN-EQUAL pair was re-run on 3000+ inputs: 0 differences (old 464, seed 5 104, seed 6 115).
- Seed 5 UNKNOWN pairs were looked at to choose rules. Seed 6 UNKNOWN pairs were not looked at before the rules were fixed.

## Groups of UNKNOWN (96 different pairs; my rough grouping by pattern)
- A, 42: characters and slices of literal strings. Examples: `slen(sat(" ", y))` vs `slen(sat("a", y))`; `slice(slice(s,-1,2), neg(neg(neg(llen(l)))), 3)` = `slice(s,-1,2)`; `{b: sat(s,1)}` = `{b: slice(s,1,2)}`.
- B, 27: number arithmetic that is exact only by IEEE facts. Examples: `lt(n, sub(2, n))` = `lt(n, 1)`; `mul(slen(s), neg(add(n,n)))` = `mul(slen(s), sub(neg(n), n))`; `le(div(floor(llen(l)), llen(l)), 2)` = `lt(0, llen(l))`.
- D, 11: number ranges and ladders of literals. Examples: `or(le(-1,n), le(n,0))` = `le(n,n)`; `eq(sub(n,n), sub(n,n))` = `lt(-1, sub(n,n))` (sub(n,n) is 0 or NaN).
- C, 9: lget over lcat or list literals. Examples: `lget(lcat(l,l), llen(l), d)` = `lget(l, 0, d)`; `lget(l, 1, lget(l, 2, d))` = `lget(l, 1, d)`.
- E, 7: filter, fold, other. Example: `filter(filter(lcat(l,l), eq(x,x)), not(le(0,x)))` = `filter(lcat(l,l), lt(el,0))`.
- Best next rules (not done): `sat(s,k)` = `slice(s,k,k+1)`, and slice with end 0 or start >= end (about 10 pairs); a ladder of number literals in the decision tree (about 11); lget over lcat (about 9).

## New rules (Lean theorems in lean/Eq2.lean, model OP = Ieee.ops)
1. lt_str_empty: lt(s,"") = false. Control: lt("",s) = false is rejected.
2. sub_neg: a - (-b) = a + b. Control: a - b is rejected.
3. if_tf: b = if b then true else false. It keeps lambda bodies in one shape (bookkeeping).
4. pull_lget: f(lget(l,i,d)) = lget(map(l, x=>f(x)), i, f(d)) for a one-hole context f. Control: default left unchanged is rejected.
5. pull_fold: f(fold(l,i,(a,x)=>b(x))) = fold(l, f(i), (a,x)=>f(b(x))) when b ignores the accumulator. Control: a body that uses the accumulator is rejected.
6. eq_self_nn: x===x is true for slen, llen, sindex (never NaN). Control: floor(x) is rejected.
7. filter_unroll: filter over a list literal (up to 6 elements). Control: negated body is rejected.
- I count rules 1, 2, 4, 5, 6, 7 as the 6 real new rules. Rule 3 is bookkeeping.
- Stronger decision-tree step (not a rule): a second pass also splits on the partner atoms lt(b,a), eq(a,b) and "not NaN" of every compared pair (string and number trichotomy). Lean facts: path_str, path_num (all IEEE doubles), slen_zero_of_small, llen_zero_of_small, str_lt_nil. Controls: wrong trichotomy, no not-NaN, no length premise: all rejected.
- Use in certificates: pull_lget 13 pairs, filter_unroll 7, pull_fold 6, if_tf 4, lt_str_empty 2, eq_self_nn 2, sub_neg 1; second pass 7 pairs.
- Rule random tests: 67 of 67 pass (61 old + 6 new) in both evaluators. The 7 planted wrong rules are still caught. Fuzz: 5000 programs 0 mismatches (plain), 4000 plain + 4000 in second-pass mode 0 mismatches.

## Pass lines (PASS_LINES.md unchanged)
- P1 PASS: 0 proven-equal on wrong builds.
- P2 PASS: 0 false equal on 1000 mutants.
- P3 FAIL: seed 6 is 89.8%, needed 92%.
- P4 FAIL: old set is 87.5%, needed 92%.
- P5 PASS: new rules in Lean, 0 sorry, standard axioms (check.py items 2 and 3).
- P6 PASS: 12 controls, all fail.
- P7 PASS: 67 of 67 rules, planted caught.
- P8 PASS: 682 of 683 = 99.85% certificates accepted.
- P9 PASS: 0 differences on re-check.
- P10 PASS: check.py 2 min 16 s.
- P11 PASS, with a caveat: I wrote only in work/equiv2. Only the Kernel.lean sha is re-checked by check.py, not every old folder.

## Certificates
- 683 PROVEN-EQUAL pairs (old 464, seed 5 104, seed 6 115) gave 683 Lean files. 682 are accepted (0 error, 0 sorry, standard axioms only), mean 3.4 s each.
- Closed gaps:
  - the Small-premise rules, with statement `EqvP Pm lhs rhs` where `Pm` is the stated length premise (17 files);
  - nn_lt_lit, nn_lt_lit_rev, nn_eq_lit;
  - map_unroll and map_map, and fold over a list literal (a computation step shows that let-substitution equals the substituted term);
  - the 2 path-fact rejects (the case split now has path facts; s2b#73 is accepted).
- Not accepted: f6#104 `not(if(not(eq("",s)), le(" ",s), lt("-",s)))` = `lt(s," ")`. Lean's case split hits its recursion limit; it needs order facts between several string literals.
- A certificate is only worth what the translator (gen.ts) prints. The cert2 cross-checks (240 inputs per pair, second translator, 22 injected bugs) were NOT re-run for the new rules: not measured.

## Limits
- P3 and P4 fail. About 10 to 12 percent of right builds stay UNKNOWN (not "different").
- The second pass is tried only if the first pass fails. Pulled lambda bodies are not re-normalised, so a pair that needs both may stay unknown.
- Small premise: 17 certificates hold only when string/list lengths stay below 2^53 (JS throws earlier). A Small rule under a lambda gets no certificate (none occurred).
- Still tested only, not proven: the prover code (lib.ts), let-inlining, parsing, and the fit of the Lean model to JS.
- Processes: at most 2 of mine at a time, except a few short moments with a third (the seed builder plus one test). One Lean run grew to about 10 GB (a bad rfl in a filter_unroll certificate). I stopped it by process id and changed that step to a simp proof. None of my processes are running now. The node and lean processes still listed belong to the other helper.
- Seed 5 was used to choose rules, so its 84.6% is a development number.

## Files and re-run (all under C:\Users\ilver\Desktop\AI\work\equiv2\)
- PASS_LINES.md (unchanged), PASS_RESULT.md, check.py, check.log, summarize.js.
- results/ (summary.txt, summary.json, unknown_groups.json, final/, mutants_0.jsonl, mutants_1.jsonl, rule_tests.txt).
- toy/ (copy of core1, core1_fix, core1_fix2, equiv1 with the new toy/equiv1/lib.ts; fresh builds in toy/core1_fix2/results/f5_*.jsonl and f6_0.jsonl).
- lean/ (Eq2.lean, Eq2P.lean, CtlEq2.lean; they import the old .olean files via LEAN_PATH).
- cert/ (gen.ts, lib.ts, run.ts, compile.py, certs_final2/ with the 683 files, res_final2.json).
- Re-run: `python check.py` (2 min, real Python).
- Build a seed: `cd toy/core1_fix2; CAP=400000 SMAX=8 ONLY=Q6 node fix2.ts f6 0 1 60 6`.
- Prover: `cd toy/equiv1; TAGDIR=final node run2.ts old|f5|f6 0 1`.
- Mutants: `node mutants.ts 0 2 1000` and `node mutants.ts 1 2 1000`.
- Certificates: `cd cert; node run.ts old,f5,f6 certs_final2; python compile.py certs_final2 res.json --all` (about 20 min).
