# core1_fix: asking the old code better questions (2026-11-23)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. core1 problem: rebuilding from the old code's answers gave 8-12% wrong programs, nearly all wrong only on rare inputs.
2. Fix: Q1 = edge inputs (NaN, -0, Infinity, the program's own constants and neighbours, lengths near them). Q2 = check each candidate on 4,000 random inputs + ask where fitting candidates disagree. Q3 = both.
3. Judge stricter than core1: the same 2,000 random inputs PLUS a separate edge set written by different code (about 2,100 inputs per program).
4. Same 180 hidden programs and builder as core1 (seed 2, CAP=400000, SMAX=8), plus fresh seed 3. Baselines rebuild exactly core1's programs (180/180).
5. Q3 wrong-of-built 0.8% on seed 2 (1/129) and 0.8% on seed 3 (1/130). F3 (core1 way) 12.0% / 8.2%; F1 64 examples 9.8% / 4.7%.
6. Small programs: 0 wrong for Q1, Q2, Q3 on both seeds.
7. "Can't" +2.2 points on both seeds; 7 of the 8 programs that moved to "can't" had been WRONG before, 1 had been right.
8. Against F3, Q3 fixed 11 + 7 programs and broke 0.
9. Both remaining Q3 wrong cases are the same kind: hidden "text is empty", built "text < ' '"; differ only for text starting with a control character like "\u0000".
10. All 8 pass lines PASS. Cost: about 2,300 questions to the old code per program (F3 about 56), but only about 4 answers end up in the wish.

## Table (180 programs per seed)
| seed | variant | built | right | WRONG | can't | wrong of built | small / mid / big | questions | answers in wish | ms |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | F1 (64) | 73.3% | 66.1% | 7.2% | 26.7% | 9.8% (13/132) | 1.7 / 16.3 / 16.1% | 64 | 64 | 6,700 |
| 2 | F3 | 73.9% | 65.0% | 8.9% | 26.1% | 12.0% (16/133) | 6.9 / 16.3 / 15.6% | 56 | 2.7 | 816 |
| 2 | Q1 | 71.7% | 70.0% | 1.7% | 28.3% | 2.3% (3/129) | 0 / 4.7 / 3.6% | 412 | 4.0 | 988 |
| 2 | Q2 | 71.7% | 70.0% | 1.7% | 28.3% | 2.3% (3/129) | 0 / 7.0 / 0% | 2,006 | 3.9 | 4,725 |
| 2 | Q3 | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | 0 / 2.3 / 0% | 2,301 | 4.1 | 4,719 |
| 2 | Q3n (no disagree) | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | 0 / 2.3 / 0% | 2,301 | 4.1 | 903 |
| 3 | F1 | 71.1% | 67.8% | 3.3% | 28.9% | 4.7% (6/128) | 0% small | 64 | 64 | 7,485 |
| 3 | F3 | 74.4% | 68.3% | 6.1% | 25.6% | 8.2% (11/134) | 3.4 / 8.5 / 17.9% | 54 | 2.6 | 834 |
| 3 | Q1 | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | 0 / 0 / 4.2% | 401 | 3.9 | 1,130 |
| 3 | Q2 | 71.1% | 70.0% | 1.1% | 28.9% | 1.6% (2/128) | 0 / 2.2 / 4.3% | 2,006 | 4.0 | 4,841 |
| 3 | Q3 | 72.2% | 71.7% | 0.6% | 27.8% | 0.8% (1/130) | 0 / 0 / 4.2% | 2,309 | 4.0 | 4,787 |
| 3 | Q3n | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | 0 / 0 / 4.2% | 2,298 | 4.0 | 1,069 |
- 0 built programs fail their own answers. Counts add up.
- With the stricter judge, F1 and F3 on seed 2 have 3 more wrong each than core1 reported (found by the edge set).

## Remaining wrong cases (by hand)
- Q3: seed 2 #121 hidden `eq(sat(s,3), cat(s,s))` ("s is empty"), built `lt(s, " ")`, first difference s = "\u0000" (" " is the builder's own literal; no control characters asked). Seed 3 #25 hidden `filter(l, x => eq("", x))`, built `filter(l, el => lt(el, " "))`, first difference [["\u0000"]].
- Q1 only: seed 2 #65 hidden |x| >= 1, built lt(0.5, x*x) (x = -0.785); #155 hidden 1 <= n, built lt(0.5, n) (n = 0.73): boundaries from arithmetic, not constants.
- Q2 only: seed 2 #19 slice(t,0,10) vs t ("hello world"); #66 floor(x-1) vs floor(x)-1 (x = -1e-300); seed 3 #78 cat(sat(s,10), s) vs s. Q2 uses no constants: random pool rarely has long text or tiny numbers.
- Moved to "can't": seed 2 #115, #101, #110, #22 (all WRONG under F3); seed 3 #120, #44, #5 (WRONG under F3), #19 (RIGHT under F3, Q3 out of time).

## Pass lines (written after the seed-1 dev run started, before any result seen; not changed)
1 counts add up, 0 own-wish failures PASS. 2 F1/F3 reproduce core1 180/180 PASS. 3 Q3 wrong-of-built <= 1%, small 0 PASS (0.8, 0.8). 4 Q3 "can't" <= +3 points PASS (+2.2).
5 Q1 PASS (2.3 <= 6.0; 0.8 <= 4.1). 6 Q2 PASS (2.3; 1.6). 7 every wrong case listed PASS. 8 time PASS.

## TESTED vs PROPOSAL
- TESTED: edge questions + big pool checked against the old code cut wrong-of-built from 8-12% to 0.8%; 0 right programs broken; small programs 0 wrong.
- TESTED: disagreement questions added nothing over checking the full pool (Q3 = Q3n wrong count, 4-5x slower); they would only help if questions to the old code were expensive.
- PROPOSAL: add control characters and neighbours of the BUILDER's own literals to edge questions (likely catches both remaining cases). Boundaries from arithmetic (x*x vs 0.5) need more than constants.

## Honest limits
- Q1/Q3 use only the old program's number/text constants to choose questions; nothing else of its structure. Q2 uses no constants.
- Two changes after the seed-1 dev run, before finals: (a) lengths near constants (c-1, c, c+1), after a dev miss found by the judge's "hello world" (tuned to the judge's input kind, different seed); (b) if the disagreement build finds nothing, retry a plain build. Dev before: Q3 0.8%; after: 0%.
- The judge edge set is separate code, not using the program's constants, but written knowing core1's failure types; values overlap with Q1's. A test, not a proof.
- Q2's random pool uses the same random-value maker as the judge's random inputs (different samples).
- About 2,300 questions per program (cheap here: the old code is just run). "Can't" about 28% (plain enumerator limit).
- CPU: wall 10 minutes for both finals on 15 processes; summed process time about 118 minutes + about 110 for dev runs (over the 60-minute budget if counted as CPU).

## Files and re-run (toyworld/core1_fix/)
hidden.ts (`node hidden.ts 2` checks 180/180 vs core1), edges_q1.ts, edges_judge.ts, enum_multi.ts, fix.ts, summarize.ts, run.sh, PASS_LINES.md, results/ (dev_*, dev2_*, final2_*, final3_*).
`CAP=400000 SMAX=8 sh run.sh final2 60 2 15`; `CAP=400000 SMAX=8 sh run.sh final3 60 3 15`; `node summarize.ts final2 final`.
