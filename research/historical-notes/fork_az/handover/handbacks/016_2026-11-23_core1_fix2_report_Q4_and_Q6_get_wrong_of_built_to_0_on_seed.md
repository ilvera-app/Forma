time: 2026-11-23T00:40:50.654Z
source: agent-a1db83e858acec5f7.jsonl
(helper output, saved verbatim; not owner text)

core1_fix2 report: Q4 and Q6 get wrong-of-built to 0 on seeds 2, 3 and fresh seed 4; but pass line 3 FAILS on seed 3 (Q6 "can't" +1.6 points vs Q3).

SUMMARY
1. New folder toyworld/core1_fix2/. core1 and core1_fix are not edited, only imported.
2. Q4 asks the old code at the candidate's own literals and neighbours, and at points where the candidate's output flips. Flip points are found by sweeping numbers, chars and lengths, then bisecting (adjacent doubles, adjacent char codes).
3. Q5 is type-general edges (control chars, lone surrogates, 0xFFFF, long text, nested empty). Q6 = Q3 + Q4 + Q5.
4. Judge = core1_fix random 2,000 + its edge set + a NEW third set (judge3.ts, separate code, about 2,800 inputs per program).
5. Q6 wrong-of-built is 0 on seed 2 (0/128), seed 3 (0/127) and seed 4 (0/130). Q4 (Q3 + Q4 only) is also 0 on all three. Q3 alone has 1 wrong per seed.
6. judge3 found no wrong program that the other two sets missed.
7. Q6 broke 0 programs that Q3 had right. Q6 fixed 1 on seed 2 and 0 on seeds 3 and 4.
8. Only 1 of the 3 old Q3 wrong programs became RIGHT (seed 2 #121). The other two (seed 3 #25, seed 4 #147) became "can't". Q4/Q6 turn a wrong program into "can't" there, not into a right one. I did not look into why the builder fails on them.
9. PASS: lines 1, 2, 4, 5, 6, 7. FAIL: line 3. "Can't" rose 0.6 (seed 2), 1.6 (seed 3), 0.6 (seed 4) points over Q3. On seed 3 three programs moved to "can't" (#25, #154, #20).
10. Seed 3 cause, from candidate counts: #154 and #20 hit the cumulative build budget (4×CAP) with one extra round and extra answers (Q3 finished at 1.54M and 1.10M candidates, Q6 went past 1.6M). #25 is "out of time" in the builder. I did not change any pass line or budget.

TABLE (180 programs per seed; Q3/Q4/Q6; answers per program about 4)
| seed | variant | built | right | WRONG | can't | wrong of built | questions | ms/program |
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

By size (small 3-5 / mid 6-8 / big 9-12): wrong-of-built is 0 in all three for Q6 on every seed. Seed 4 Q3 had its one wrong in mid (1/39). Seed 4 can't for Q6 is 1.7 / 36.7 / 45.0%. Seed 2's first run also had an F1 (64 random examples) baseline row: 9.8% wrong-of-built.

Questions per program: Q6 is about 3,100 (Q3 about 2,300). 0 built programs failed their own answers on any seed.

TIME
- Seed 2 first run took 1,041 s on a machine crowded by duplicate runs; that run still included the F1 baseline.
- Clean final runs: seed 2 (s2b) 399 s, seed 3 357 s, seed 4 317 s, 12 processes each. That is about 18 min in total (line 7 PASS).
- Total session time was much longer because of the crashes and reruns below.

REMAINING WRONG CASES (all looked at)
- Q3 only, not in Q4 or Q6:
  - Seed 2 #121: hidden `eq(sat(s,3), cat(s,s))` ("s is empty"), built `lt(s," ")`, differs at "\u0000". Q4 and Q6 now build it right.
  - Seed 3 #25: hidden `filter(.., eq("",x))`, built `lt(el," ")`, differs at [["\u0000"]]. Q4 and Q6 give "can't".
  - Seed 4 #147: hidden `filter([s], x=>eq(x,""))`, built `filter([s], el=>lt(s," "))`, differs at ["\u0000\udc00", 4.99..]. Q4 and Q6 give "can't".
- Q4 and Q6: no wrong program on any seed.
- Spot check of 8 Q6 builds on seed 2: 27 of 128 are textually identical to the hidden program; the 8 differing ones I looked at are plausible equivalents (e.g. `[y,x]` vs `lcat([y],[x])`).

TESTED vs PROPOSAL
- TESTED: Q4 alone already reaches wrong-of-built 0 on 3 seeds, and Q5 on top adds nothing in these runs (Q5 alone was not run). Q4 literal neighbours plus flip bisection found the "\u0000" case on seed 2. The x*x vs 0.5 case from Q1-only runs is covered by flip bisection but was not run separately, since Q1-only was not rerun.
- PROPOSAL, not tested: raise the build budget in later rounds so the extra answers do not push programs to "can't". That would address the seed 3 pass-line miss, but it needs a new pass line.

LIMITS
- Seed 4 was run only in the final run, but seeds 2 and 3 were looked at while developing.
- Three changes were made after looking at crashes or timing, before the final runs. They apply to Q3 too and none looks at wrongness: shrinking of long counterexamples, and a rule that skips long lists (more than 12 elements, or over 150 chars) as builder probes and examples. This was needed because a fold-with-cat can double strings until the JS string limit and crash the builder. It never triggered a shrink in the seed 2 run (0 shrunk, 0 skipped); the final seeds 3/4 runs did not record this.
- Seed 2 was run twice: once with the old long-value rule (s2) and once with the final code (s2b). Both give Q6 0 wrong.
- The judge shares input kinds (control chars, near-integer doubles) with Q4/Q5. It is separate code but not independent in spirit.
- The Q4 questions look inside our candidate, which is allowed, but each candidate is checked only on about 10 random bases.
- Questions per program are cheap here, since the old code is just run.

FILES (all in C:\Users\ilver\Desktop\AI\toyworld\core1_fix2\)
- PASS_LINES.md (written before any result), fix2.ts, q45.ts (Q4 and Q5), judge3.ts, summarize.ts, run.sh
- results/: s2_*, s2b_*, s3_*, s4_* (jsonl, logs, *_summary.txt, *_wall.txt)

RE-RUN
Run from core1_fix2. Same setup as for the results above: `export CAP=400000 SMAX=8 ONLY=Q3,Q4,Q6`, then:
- `sh run.sh s2b 60 2 12`
- `sh run.sh s3 60 3 12`
- `sh run.sh s4 60 4 12`
- Summary files are in results/<tag>_summary.txt.
