# core1_fix2: asking at the candidate's own boundaries (2026-11-23)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. toyworld/core1_fix2/ (core1 and core1_fix only imported).
2. Q4 asks the old code at the CANDIDATE's own literals and neighbours, and at points where the candidate's output flips (sweep numbers, chars, lengths, then bisect to adjacent doubles / char codes).
3. Q5 = type-general edges (control chars, lone surrogates, 0xFFFF, long text, nested empty). Q6 = Q3 + Q4 + Q5.
4. Judge = core1_fix random 2,000 + its edge set + a NEW third set (judge3.ts, separate code, about 2,800 inputs per program).
5. Q6 wrong-of-built 0 on seed 2 (0/128), seed 3 (0/127), fresh seed 4 (0/130). Q4 (Q3 + Q4) also 0 on all three. Q3 alone 1 wrong per seed.
6. judge3 found no wrong program the other two sets missed.
7. Q6 broke 0 programs Q3 had right; fixed 1 on seed 2.
8. Of the 3 old Q3 wrong programs, 1 became RIGHT (seed 2 #121), 2 became "can't" (seed 3 #25, seed 4 #147): wrong turns into "can't", not right.
9. PASS lines 1, 2, 4, 5, 6, 7. FAIL line 3: "can't" +0.6 (seed 2), +1.6 (seed 3), +0.6 (seed 4) points over Q3 (limit 1).
10. Seed 3 cause: #154 and #20 hit the cumulative build budget (4x CAP) with one extra round; #25 out of time.

## Table (180 programs per seed; about 4 answers per program)
| seed | variant | built | right | WRONG | can't | wrong of built | questions | ms |
|---|---|---|---|---|---|---|---|---|
| 2 | Q3 | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | 2,301 | 5,894 |
| 2 | Q4 | 71.1% | 71.1% | 0.0% | 28.9% | 0 (0/128) | 2,805 | 5,756 |
| 2 | Q6 | 71.1% | 71.1% | 0.0% | 28.9% | 0 (0/128) | 3,154 | 5,416 |
| 3 | Q3 | 72.2% | 71.7% | 0.6% | 27.8% | 0.8% (1/130) | 2,309 | 7,426 |
| 3 | Q4 | 71.7% | 71.7% | 0.0% | 28.3% | 0 (0/129) | 2,789 | 6,453 |
| 3 | Q6 | 70.6% | 70.6% | 0.0% | 29.4% | 0 (0/127) | 3,064 | 6,089 |
| 4 | Q3 | 72.8% | 72.2% | 0.6% | 27.2% | 0.8% (1/131) | 2,329 | 5,480 |
| 4 | Q4 | 72.2% | 72.2% | 0.0% | 27.8% | 0 (0/130) | 2,850 | 5,069 |
| 4 | Q6 | 72.2% | 72.2% | 0.0% | 27.8% | 0 (0/130) | 3,159 | 4,560 |
Q6 wrong-of-built 0 in small/mid/big on every seed. Seed 4 Q6 can't by size 1.7 / 36.7 / 45.0%. 0 built programs failed their own answers.

## Remaining wrong cases (Q3 only)
Seed 2 #121 `eq(sat(s,3), cat(s,s))` vs built `lt(s," ")` (at "\u0000"): Q4/Q6 build it right. Seed 3 #25 and seed 4 #147 (empty-string filters vs `lt(.," ")`): Q4/Q6 give "can't". Q4 and Q6: no wrong program on any seed. Spot check: 27 of 128 Q6 builds textually identical to the hidden program; 8 differing ones looked at are plausible equivalents.

## TESTED vs PROPOSAL
- TESTED: Q4 alone reaches wrong-of-built 0 on 3 seeds; Q5 adds nothing here. Flip bisection found the "\u0000" case.
- PROPOSAL: raise the build budget in later rounds so extra answers do not push programs to "can't" (needs a new pass line).

## Limits
Seeds 2 and 3 looked at during development; seed 4 only in the final run. Three changes after crashes/timing before finals (shrinking long counterexamples; skip lists > 12 elements or > 150 chars as probes, because fold-with-cat can double strings to the JS limit). Judge shares input kinds with Q4/Q5 (separate code, not independent in spirit). Each candidate checked on about 10 random bases for flips. Old-code questions cheap here.

## Files and re-run (toyworld/core1_fix2/)
PASS_LINES.md, fix2.ts, q45.ts, judge3.ts, summarize.ts, run.sh, results/ (s2_*, s2b_*, s3_*, s4_*).
`export CAP=400000 SMAX=8 ONLY=Q3,Q4,Q6`; `sh run.sh s2b 60 2 12`; `sh run.sh s3 60 3 12`; `sh run.sh s4 60 4 12`.
