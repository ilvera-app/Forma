time: 2026-11-23T05:14:47.948Z
source: agent-a88dc78d41e879297.jsonl
(helper output, saved verbatim; not owner text)

# cert2: testing the last untrusted link (the translator in gen.ts) in three ways (2026-11-23)
(Written by a helper agent. Pass lines are in work/cert2/PASS_LINES.md, written before the final runs, not changed after. I was not allowed to write REPORT.md; main session please save this text as work/cert2/REPORT.md.)

## Summary
1. T1 RUN BOTH: for all 421 certified pairs, the printed Lean terms (lhs and rhs) were evaluated by the Lean model's own `eval OP` on 240 inputs each (101,040 runs per side) and compared with core1 `evalA` on the ORIGINAL programs: 0 differences.
2. Inputs include -0, NaN, +-Infinity, 1e16, 5e-324, "", control characters (\u0000, \n, \u001f), lone surrogates, emoji, empty lists, records. (core1 `evalA` also agreed with node's own operators on every input: 0 differences.)
3. The printed context (C0) equals the original program's parameter types on all 421 pairs.
4. T2 SECOND TRANSLATOR (Python: new parser, new let-inlining, new typing; written from core.ts typeOf and EqModel.lean): on all 421 certified pairs, both sides, it gives the same tree as the Lean terms gen.ts printed: 842 of 842 sides agree, 0 disagreements.
5. Extra test set: 102 more programs (51 hand-made with lets, nested lambdas, NaN/-0 literals, control chars; 60 random core1; each used as (P,P)). T1: 101 of 102 agree, 1 Lean type error (finding A). T2: 202 of 204 sides agree, 2 uncovered (same program).
6. T3 MUTATION: 22 kinds of translator bug injected into copies of gen.ts / lib.ts: 22 of 22 caught (by T2 and by T1). The no-bug control changed 0 certificates.
7. Two of the 22 (let-inline, lambda-name capture) changed NO certificate on the 421 real pairs; they were caught only on the extra programs. So let-with-number and nested-lambda handling is tested by the extra set only.
8. Disagreements between translator and JS: none. One translator weakness (finding A; safe, Lean rejects the ill-typed statement). Two bugs in MY OWN test code, found and fixed (listed below).
9. Pass lines P1 to P6 all met. Quick re-run: `check.py`, 1 min 18 s, last line SUMMARY PASS.
10. Limits: tests, not a proof; 240 inputs per pair; no huge lengths (2^53 "Small" not exercised); gap pairs (26) got no certificate (optional part not done).

## Pass lines result
| line | requirement | result |
|---|---|---|
| P1 | >= 400 pairs, >= 200 inputs each | 421 pairs x 240 inputs: PASS |
| P2 | 0 unexplained disagreements Lean vs JS | 0 disagreements: PASS |
| P3 | printed C0 = parameter types | 421 of 421: PASS |
| P4 | T2 covers >= 95% of pairs | 421 of 421 certified (522 of 523 with extras): PASS |
| P5 | T2 agrees on all covered pairs | 0 disagreements: PASS |
| P6 | >= 10 bug kinds, 100% caught | 22 of 22: PASS (let/lambda kinds only on the extra programs) |

Method note (not a change of the lines): the extra programs were added after the lines were written, to give let and nested lambdas something to test. Lines are met on the 421 real pairs alone, except two bug kinds (let, lambda capture) can only be shown on the extras.

## Disagreements and findings (all)
- gen.ts vs JS (T1): none. gen.ts vs T2: none.
- Finding A (gen.ts, safe): extra program `lcat((let v1 = sub(x, 0) in []), filter([], x1_1 => lt(x, x)))` (Kx_x_r2). Element type of the empty lists is ambiguous. gen.ts printed `Expr.nil` at `Ty.num.list` where `Ty.str.list` was needed; Lean refuses to elaborate ("Application type mismatch"). A weakness in typing empty lists, but it fails safe (an ill-typed statement cannot be accepted). My T2 also could not type it. Not in the 421 pairs.
- My test bug 1 (T1 harness): first full run showed 72 "errors" (Unknown identifier C1): my eval file defined only C0, but terms under map/filter/fold use C1, C2... Fixed (all abbrevs copied); those 72 re-run: 0 differences. The other 349 had no errors or differences. Not a gen.ts bug.
- My test bug 2 (T2): first run left 17 sides uncovered, e.g. `lget([], i, r).b` (empty list type comes from the default argument; my typing tried the list first). Fixed. gen.ts was right, mine was weaker. Now 0 uncovered on the 421.
- Model gaps: none seen.
- Sanity: OP.zero, OP.nzero, OP.one, OP.negone, OP.inf equal the numbers T2 assumes (checked in Lean, opcheck.lean).

## T3 table (mutation control)
"T2 flags" = changed certificates where T2 sees a different statement. "T1 flags" = of sampled changed certificates (up to 8 per bug), those where Lean-eval differs from JS or Lean refuses the statement. Some changed certificates differ only inside the proof text, not the statement; no tool should flag those (why T2 flags < changed in some rows).
| # | injected bug | certs changed | T2 flags | T1 sampled | T1 flags |
|---|---|---|---|---|---|
| 1 | subtraction arguments swapped | 24 | 24 | 8 | 8 |
| 2 | a negation dropped | 29 | 28 | 8 | 8 |
| 3 | sign of finite number literal flipped | 160 | 156 | 8 | 8 |
| 4 | literal -0 printed as +0 | 5 | 2 | 5 | 1 |
| 5 | literal NaN printed as Infinity | 1 | 1 | 1 | 1 |
| 6 | last char of string literal off by one | 136 | 136 | 8 | 7 |
| 7 | lt printed as le | 69 | 40 | 8 | 3 |
| 8 | eq printed as lt | 64 | 41 | 8 | 7 |
| 9 | and printed as or | 11 | 11 | 8 | 6 |
| 10 | if branches swapped | 67 | 32 | 8 | 5 |
| 11 | slice start/end swapped | 23 | 23 | 8 | 7 |
| 12 | cat/lcat arguments swapped | 104 | 103 | 8 | 5 |
| 13 | lget index/default swapped | 72 | 72 | 8 | 8 |
| 14 | sindex arguments swapped | 11 | 11 | 8 | 8 |
| 15 | record field a/b swapped | 99 | 99 | 8 | 8 (all by Lean type error) |
| 16 | fold accumulator/element binders swapped | 13 | 13 | 8 | 8 (4 by Lean type error) |
| 17 | variable index from the other end | 323 | 322 | 8 | 8 (5 by Lean type error) |
| 18 | list literal in reverse order | 81 | 80 | 8 | 6 |
| 19 | floor printed as neg | 16 | 16 | 8 | 7 |
| 20 | sub printed as add | 26 | 26 | 8 | 5 |
| 21 | let-inline: let-bound number replaced by 0 (lib.ts, shared with prover) | 3 | 3 | 3 | 3 |
| 22 | all lambda binders one name (capture) (lib.ts) | 2 | 2 | 2 | 1 |
| - | CONTROL: no bug | 0 | 0 | 0 | 0 |
Caught: 22 of 22. Notes: (a) bugs 5, 21, 22 changed nothing (or only extras) on the 421 real pairs; the numbers above include the extra programs. (b) For 4 and 21 the prover's own equality check also refused some real pairs (3 pairs did not generate) because the bug broke only one side; the dangerous case is a bug on both sides, shown by the extra (P,P) programs. (c) The let and lambda bugs sit in lib.ts `prepProg`, which the prover and the translator SHARE: invisible to the prover and to Lean; only comparison with the original text (T1, T2) sees it. (d) I did not measure whether Lean's own proof check also rejects each mutant.

## What this does and does not show
- Shows: on 421 real pairs plus 102 extras, the statement Lean checks is the program the JS evaluator runs (240 inputs each), and an independent second translator prints the same term. 22 deliberate bugs of the worrying kinds would have been noticed.
- Does not show: a proof of the translator; behaviour on untried inputs; the Small premise (lengths >= 2^53); blind spots shared by gen.ts and my code (record fields only {a,b}; eq only on num/str/bool; both read core.ts the same way). T1 compares against evalA (which equals node's own operators on all inputs tried).
- Optional certificates for the 26 gap pairs: not done.

## Files and re-run (all in C:\Users\ilver\Desktop\AI\work\cert2\)
- PASS_LINES.md (frozen), check.py (quick, 1 min 18 s, prints SUMMARY PASS/FAIL; last run: SUMMARY PASS).
- T1: t1gen.ts (inputs and JS answers into t1/), t1run.py (Lean eval files in t1_lean/; results t1_all.json, first pass t1_res_first.json, re-run t1_res_part2.json), lrun.py.
- T2: t2.py (`python t2.py`, writes t2_res.json).
- T3: mut.py (`gen`, `t2`, `t1 8`, `report`), mutrun.ts, mg_*.ts and ml_*.ts (22 buggy copies), mut_certs/, mut_t1.json, mut_t2.json.
- Extras: extras.ts, pairs_all.ts. base_certs/ = certificates regenerated by the real gen.ts (byte-identical to work/cert1/certs for the 421, plus 102 extra); saved_certs/ = snapshot used by check.py.
- Full re-run: `node mutrun.ts base; node t1gen.ts; python t1run.py` (about 15 min, 2 Lean processes); `python t2.py`; `python mut.py gen; python mut.py t2; python mut.py t1 8; python mut.py report` (about 10 min).
- Real Python: %LOCALAPPDATA%/Programs/Python/Python312/python.exe; NODE_PATH=C:\Users\ilver\Desktop\AI\tsmeasure\tools\node_modules. Nothing outside work/cert2 was changed; no Lean process left running (the node.exe entries in the task list are not mine; mine all exited).

