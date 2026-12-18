time: 2026-11-22T23:10:41.224Z
source: agent-a6c66e307f84e40df.jsonl
(helper output, saved verbatim; not owner text)

I could not write REPORT.md (writing report files was blocked for me), so the full report is below. Everything else is saved in C:\Users\ilver\Desktop\AI\toyworld\core1_fix\.

## Summary (10 lines)
1. Problem from core1: rebuilding a program from the old code's answers gave 8-12% wrong programs. Nearly all were wrong only on rare inputs.
2. Fix tested: ask the old code better questions. Q1 = edge inputs (NaN, -0, Infinity, the program's own constants and their neighbours, lengths near them). Q2 = check each candidate on 4,000 random inputs, and also ask where several fitting candidates disagree. Q3 = both together.
3. The judge is stricter than core1's: the same 2,000 random inputs PLUS a separate edge set written by different code (about 2,100 inputs per program).
4. Same 180 hidden programs and same builder as core1 (seed 2, CAP=400000, SMAX=8), plus a fresh seed 3. The baselines rebuild exactly core1's programs (180/180).
5. Q3 wrong-of-built is 0.8% on seed 2 (1 of 129) and 0.8% on seed 3 (1 of 130). The core1 way (F3) gives 12.0% and 8.2%. 64 examples (F1) gives 9.8% and 4.7%.
6. Small programs: 0 wrong for Q1, Q2 and Q3 on both seeds.
7. "Can't" got a little worse: +2.2 points on both seeds. 7 of the 8 programs that moved to "can't" had been WRONG before; 1 had been right.
8. Against F3, Q3 fixed 11 (seed 2) + 7 (seed 3) programs and broke 0.
9. Both remaining Q3 wrong cases are the same kind. The hidden program means "text is empty", the built one means "text < ' '". They differ only for text starting with a control character like "\u0000".
10. All 8 pass lines PASS. Cost: about 2,300 questions to the old code per program (F3: about 56), but only about 4 answers end up in the wish.

## Table (all 180 programs per seed)
| seed | variant | built | right | WRONG | can't | wrong of built | wrong of built: small / mid / big | questions to old code | answers in wish | ms mean |
|---|---|---|---|---|---|---|---|---|---|---|
| 2 | F1 (64 examples) | 73.3% | 66.1% | 7.2% | 26.7% | 9.8% (13/132) | 1.7 / 16.3 / 16.1% | 64 | 64 | 6,700 |
| 2 | F3 (core1 way) | 73.9% | 65.0% | 8.9% | 26.1% | 12.0% (16/133) | 6.9 / 16.3 / 15.6% | 56 | 2.7 | 816 |
| 2 | Q1 edges | 71.7% | 70.0% | 1.7% | 28.3% | 2.3% (3/129) | 0 / 4.7 / 3.6% | 412 | 4.0 | 988 |
| 2 | Q2 pool + disagree | 71.7% | 70.0% | 1.7% | 28.3% | 2.3% (3/129) | 0 / 7.0 / 0% | 2,006 | 3.9 | 4,725 |
| 2 | **Q3 both** | 71.7% | 71.1% | 0.6% | 28.3% | **0.8% (1/129)** | 0 / 2.3 / 0% | 2,301 | 4.1 | 4,719 |
| 2 | Q3n (Q3 without disagree) | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | 0 / 2.3 / 0% | 2,301 | 4.1 | 903 |
| 3 | F1 | 71.1% | 67.8% | 3.3% | 28.9% | 4.7% (6/128) | 0% small (mid/big in summary file) | 64 | 64 | 7,485 |
| 3 | F3 | 74.4% | 68.3% | 6.1% | 25.6% | 8.2% (11/134) | 3.4 / 8.5 / 17.9% | 54 | 2.6 | 834 |
| 3 | Q1 | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | 0 / 0 / 4.2% | 401 | 3.9 | 1,130 |
| 3 | Q2 | 71.1% | 70.0% | 1.1% | 28.9% | 1.6% (2/128) | 0 / 2.2 / 4.3% | 2,006 | 4.0 | 4,841 |
| 3 | **Q3** | 72.2% | 71.7% | 0.6% | 27.8% | **0.8% (1/130)** | 0 / 0 / 4.2% | 2,309 | 4.0 | 4,787 |
| 3 | Q3n | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | 0 / 0 / 4.2% | 2,298 | 4.0 | 1,069 |

- 0 built programs fail their own answers, in every variant. The counts add up everywhere.
- With the stricter judge, F1 and F3 on seed 2 each have 3 more wrong programs than core1 reported. The new edge set found them; the random part matches core1 exactly (10 and 13 wrong).
- Full tables per size are in `results/final2_summary.txt` and `results/final3_summary.txt`.

## Every remaining wrong case (looked at by hand)
**Q3 (same for Q3n):**
- **Seed 2 #121.** Hidden `eq(sat(s,3), cat(s,s))`, which means "s is empty". Built `lt(s, " ")`. First difference: s = "\u0000". The old program has no text constants, and " " is the builder's own literal, so Q1 never asked near it. The questions have no control characters.
- **Seed 3 #25.** Hidden `filter(l, x => eq("", x))` (with an unused let). Built `filter(l, el => lt(el, " "))`. First difference: [["\u0000"]]. Same miss, inside a list.

**Q1 only (besides the #121 / #25 kind):**
- Seed 2 #65: hidden is true when |x| >= 1; built `lt(0.5, x*x)`. First difference: x = -0.785.
- Seed 2 #155: hidden "1 <= n"; built `lt(0.5, n)`. First difference: n = 0.73.
- These are boundaries between 0.5 and 1 that come from arithmetic, not from any constant. Q1 checks only 64 random inputs after the edges.

**Q2 only (besides the #121 / #25 kind):**
- Seed 2 #19: hidden `slice(t, 0, 10)`, built `t`. First difference: "hello world" (needs text longer than 10).
- Seed 2 #66: hidden `floor(x - 1)`, built `floor(x) - 1`. First difference: x = -1e-300.
- Seed 3 #78: hidden `cat(sat(s, 10), s)`, built `s`. Needs text longer than 10.
- Q2 does not use constants, so its random pool almost never has long text or tiny numbers.

**Examples that F3 got wrong and Q3 built right (seed 2):**
- `eq(n, n)` built as `true` (wrong at NaN).
- `lt(y, 0.5)` built as `lt(y, 1)`.
- `and(eq(0.5, x), eq(x, x))` built as `false`.
- "last element is 0.5" (a fold) built as `eq(0.5, l[2])`.
- `slice(t, 0, 10)` built as `t`.
- `floor(x - 1)` built as `floor(x) - 1` (wrong at -1e-300).

**Programs that moved from built to "can't":**
- Seed 2: #115, #101, #110 and #22. All 4 were WRONG under F3.
- Seed 3: #120, #44 and #5 were WRONG under F3. #19 was RIGHT under F3 (`floor(lget(map(l, el => el.a), 0, 0))`), and Q3 ran out of time on it.

## Pass lines
They were written in `PASS_LINES.md` after the seed-1 dev run had started but before any result was seen, and they were not changed.
1. **PASS:** counts add up, 0 own-wish failures.
2. **PASS:** F1 and F3 build the same program as core1 for 180/180.
3. **PASS:** Q3 wrong-of-built is 0.8% and 0.8% (line: at most 1%); small programs 0 and 0.
4. **PASS:** Q3 "can't" is +2.2 and +2.2 points over F3 (line: at most 3).
5. **PASS:** Q1 is 2.3% (at most 6.0% allowed) and 0.8% (at most 4.1%).
6. **PASS:** Q2 is 2.3% (at most 6.0%) and 1.6% (at most 4.1%).
7. **PASS:** every wrong case is listed above.
8. **PASS:** 300 s + 307 s wall time for both final runs.

## TESTED vs PROPOSAL
**TESTED** (these two seeds, this toy core set, this enumerator):
- Edge questions plus a big pool checked against the old code cut wrong-of-built from 8-12% to 0.8%. 0 right programs were broken. Small programs had 0 wrong.
- The "disagreement questions" (ask where fitting candidates disagree most) added nothing over checking the full pool. Q3 and Q3n have the same wrong count, and Q3 is 4-5x slower. The reason: candidates are compared on pool inputs, and the pool is checked against the old code anyway. They would only help if questions to the old code were expensive.

**PROPOSAL** (untested):
- Add control characters and neighbours of the builder's own literals to the edge questions. This would likely catch both remaining cases.
- Boundaries that come from arithmetic (like x*x against 0.5) need more than constants.

## Honest limits
- **What Q1 and Q3 use beyond the wish:** only the old program's number and text constants, used to choose questions. Nothing else from its structure. Q2 uses no constants.
- **Two changes were made after the seed-1 dev run, before the finals:**
  - (a) "Lengths near constants": text and lists of length c-1, c, c+1. This came after a dev miss on text longer than 10, found by the judge's "hello world". So it is tuned to the kind of input the judge has, but on a different seed.
  - (b) If the disagreement build finds nothing, retry a plain build. Dev showed the extra probe inputs raised "can't".
  - Dev before these changes: Q3 was 0.8%; after them, 0%.
- **The judge edge set** is separate code and does not look at the program's constants. But I wrote it knowing the core1 failure types, and its values overlap with Q1's (NaN, -0, the next numbers next to small whole numbers). It is a test, not a proof.
- Q2's random pool uses the same random-value maker as the 2,000 random judge inputs (different samples).
- The wish stays small (about 4 answers), but each program costs about 2,300 questions to the old code. That is cheap here because the old code is just run.
- "Can't" is still about 28%, mostly big programs. This is the limit of the plain enumerator.
- **CPU over budget:** wall time was 10 minutes for both finals on 15 processes. But summed process time was about 118 minutes, plus about 110 for the two dev runs. That is over "about 60 minutes CPU" if counted as CPU time.

## Files (C:\Users\ilver\Desktop\AI\toyworld\core1_fix\)
Nothing in core1 or any other existing file was edited.
- `hidden.ts`: the same hidden programs as core1; `node hidden.ts 2` checks 180/180 against core1.
- `edges_q1.ts`: the builder's edge questions.
- `edges_judge.ts`: the judge's edge set (separate code).
- `enum_multi.ts`: a copy of core1's enumerator that can return several fitting programs; K=1 gives the old behaviour.
- `fix.ts`: all variants plus the judge.
- `summarize.ts`, `run.sh`, `PASS_LINES.md`.
- `results/`: dev_*, dev2_*, final2_*, final3_* (jsonl, logs, summary, wall).

## Re-run (Git Bash)
```
cd /c/Users/ilver/Desktop/AI/toyworld/core1_fix
CAP=400000 SMAX=8 sh run.sh final2 60 2 15
CAP=400000 SMAX=8 sh run.sh final3 60 3 15
node summarize.ts final2 final   # adds the core1 reproduce check
```
