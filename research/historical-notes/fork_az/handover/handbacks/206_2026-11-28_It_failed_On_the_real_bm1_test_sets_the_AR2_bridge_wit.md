time: 2026-11-28T04:10:42.400Z
source: agent-abec278081e10d0d1.jsonl
(helper output, saved verbatim; not owner text)

**It failed.** On the real bm1 test sets, the AR2 bridge with the frozen whole Qwen2.5-Coder-0.5B is no better than chance on T3 or T4. It is also no better than the scrambled-weights arm or the hand-feature arm. The toy-task win from AR2 does not carry over.

What ran: the AR2 code was copied into ar3/ with small changes (Idle priority, 2 threads, position table 256 to 1024, a yes/no verdict loss, test run once). Training used bm1 train only: T3 has 266 items, each also shown with A and B swapped. T4 has 100 items. The setting (LR 3e-4, 20 epochs) was picked on T3 dev and the epoch on each family's dev. All 3 arms got 3 seeds each (0, 1, 2) and the same steps.

**Test results** (mean over 3 seeds, ± binomial SE):

| | donor | scrambled | hand | baseline |
|---|---|---|---|---|
| T3 label accuracy (n=128) | 0.432 ±0.044 | 0.487 ±0.044 | 0.479 ±0.044 | always-same 0.50 |
| T3 full bm1 grade.py score | 0.138 | 0.164 | 0.128 | always-same 0.50, random testing 0.92 |
| T4 label accuracy (n=66) | 0.490 ±0.062 | 0.520 ±0.061 | 0.510 ±0.062 | always-no-bug 0.50 |
| T4 full bm1 grade.py score | 0.187 | 0.172 | 0.242 | 0.50 |

- **Dev looked better than test:** dev label accuracy was about 0.58 to 0.62 for every arm, but test dropped to 0.43 to 0.52.
- **Full score:** the model gives only a verdict, so bm1 scores every "different" answer 0 (it has no counterexample). The full score therefore counts only right "same" answers. Full T3 credit needs a counterexample, and this model cannot make one. The same holds for T4 and bug inputs.

**Pass lines** (in ar3/PASS_LINES.md, written before the test run; the dev-picked setting was added before test):

| Line | T3 | T4 |
|---|---|---|
| Q1: donor beats scrambled by >2 SE | FAIL (-0.055, SE 0.033, z=-1.7) | FAIL (-0.030, SE 0.043) |
| Q2: donor beats hand by >2 SE | FAIL (-0.047, SE 0.028, z=-1.6) | FAIL (-0.020, SE 0.046) |
| Q3: donor beats 0.50 by >2 SE | FAIL (0.432, z=-1.5) | FAIL (0.490) |
| Q4: full score vs random testing 0.92 (reference only) | FAIL (0.138) | not applicable |

**By difficulty** (T3 test, donor / scrambled / hand):
- Easy (n=44): 0.64 / 0.64 / 0.77
- Medium (n=59): 0.28 / 0.33 / 0.25
- Hard (n=25): 0.43 / 0.59 / 0.49

In bm1 the difficulty label goes with the answer: easy items are almost all "different" and medium almost all "same". So this table mostly shows that every arm leans toward "different". The donor said "same" 34% of the time and got only 28% of the truly "same" items right. T4 is similar: easy 0.62, medium 0.33, hard 0.53 for the donor.

**Examples I checked** (donor, T3 test, 5 right and 5 wrong):
- The right ones are mostly obvious changes in a constant or operator, such as `c*2` vs `c*3`, correctly called "different". One loop-vs-filter rewrite was correctly called "same".
- The wrong ones are real model errors:
  - `sort().reverse()` vs `sort((p,q)=>q-p)` is truly the same, but it said "different".
  - Two filter pairs that differ only on the input `[0]` were called "same".
  - A trap pair that differs only when p = -503 was called "same".
  - A max-reduce vs a min was called "same".
- The labels and the grader were right on every example. The model reacts to how the code looks, not to what it computes.

**Limits:**
- Training data is tiny (266 and 100 items), and bm1 splits by generator family, so every test family is new. AR2 had about 700 training items from the same generator as its test. That is the most likely reason the gain disappears, but I have not tested it.
- Dev is small (70 and 34 items), so the dev pick was noisy.
- Only 2 settings were tried, on T3 dev. T4 reused them without its own search.
- There is no way for the model to output a counterexample or a bug input.

Hard rules were kept: one Python process of mine at a time, Idle priority, 2 threads, a timeout on every run, no edits outside ar3/, no network or GPU. No processes are left running.

Files are in C:\Users\ilver\Desktop\AI\ar3:
- REPORT.md
- PASS_LINES.md
- out\tables_T3_test.md, out\tables_T4_test.md
- out\answers_*.jsonl (the answer files graded by bm1)
- logs\grade_*.log
- out\T3_*.json, out\T4_*.json (raw run results)
- prep.py, train.py, analyze.py, examples.py
