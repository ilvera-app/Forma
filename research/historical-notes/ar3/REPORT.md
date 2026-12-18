# AR3: the AR2 bridge on the REAL benchmark bm1 (T3, T4) (2026-11-28)

**Short answer: it fails.** On bm1 test the donor arm is no better than chance and no better than the scrambled or hand controls. AR2's toy-task win does not carry over to bm1.

## What was run
- The AR2 code, copied into ar3/ (extract.py, pca.py, model.py, train.py; only small changes: Idle priority, 2 threads, position table 256 -> 1024, a binary verdict loss, test evaluated once with the weights picked on dev).
- Frozen whole Qwen2.5-Coder-0.5B (layers 0-13), token states of layers 5/9/13, PCA 512. Q-Former bridge plus concept-graph core, 4 rounds, about 2.7M trainable weights.
- Input = only what bm1 `--view` shows: domain + function A + function B (T3), or doc + examples + function source (T4).
- Train on bm1 train only: T3 has 266 items (each also used with A and B swapped), T4 has 100. Epoch picked on dev (T3 70, T4 34 items). Test run once (T3 128, T4 66). Settings were picked on T3 dev with seed 0 (LR 3e-4, 20 epochs, see PASS_LINES.md). Seeds 0/1/2, 3 arms, the same steps for every arm.
- Grading: label accuracy from the model's verdict. Full score from bm1's own grader (`grade.py --grade t3|t4 test answers.jsonl`), files in out/answers_*.jsonl and logs/grade_*.log.

## Results (test, mean over 3 seeds, binomial SE)

| family / number | donor | scrambled | hand | trivial / baseline |
|---|---|---|---|---|
| T3 label accuracy (n=128) | 0.432 +-0.044 | 0.487 +-0.044 | 0.479 +-0.044 | always-same 0.50 |
| T3 full bm1 score (mean of seeds) | 0.138 | 0.164 | 0.128 | always-same 0.50; random testing 0.92 |
| T4 label accuracy (n=66) | 0.490 +-0.062 | 0.520 +-0.061 | 0.510 +-0.062 | always-no-bug 0.50 |
| T4 full bm1 score (mean of seeds) | 0.187 | 0.172 | 0.242 | always-no-bug 0.50 |

Paired differences on test (per item, mean over seeds):
- T3: donor - scrambled -0.055 (SE 0.033, z=-1.7); donor - hand -0.047 (SE 0.028, z=-1.6); donor vs 0.50: -0.068 (z=-1.5).
- T4: donor - scrambled -0.030 (SE 0.043); donor - hand -0.020 (SE 0.046); donor vs 0.50: -0.010.

Train / dev / test label accuracy (mean of 3 seeds, at the chosen epoch):

| | donor | scrambled | hand |
|---|---|---|---|
| T3 train | 0.80 | 0.89 | 0.70 |
| T3 dev | 0.624 | 0.614 | 0.581 |
| T3 test | 0.432 | 0.487 | 0.479 |
| T4 train | 0.82 | 0.76 | 0.79 |
| T4 dev | 0.588 | 0.559 | 0.618 |
| T4 test | 0.490 | 0.520 | 0.510 |

Full score is low because the model gives only a verdict. bm1 gives 0 to "different" (or "bug") with no counterexample (or bug input). So the full score counts only right "same" (or "no bug") answers. **Full T3 credit needs a counterexample. This model cannot make one.**

## Pass lines (PASS_LINES.md, written before the test run)
| line | T3 | T4 |
|---|---|---|
| Q1 donor > scrambled by >2 SE | FAIL (-0.055, z=-1.7) | FAIL (-0.030) |
| Q2 donor > hand by >2 SE | FAIL (-0.047, z=-1.6) | FAIL (-0.020) |
| Q3 donor > 0.50 by >2 SE | FAIL (0.432) | FAIL (0.490) |
| Q4 full score vs random testing 0.92 (reference) | FAIL (0.138) | n/a |

## Per difficulty (test label accuracy, mean over seeds)
| T3 | n | donor | scram | hand |
|---|---|---|---|---|
| easy | 44 | 0.636 | 0.644 | 0.773 |
| medium | 59 | 0.282 | 0.328 | 0.254 |
| hard | 25 | 0.427 | 0.587 | 0.493 |

| T4 | n | donor | scram | hand |
|---|---|---|---|---|
| easy | 28 | 0.619 | 0.631 | 0.560 |
| medium | 26 | 0.333 | 0.410 | 0.449 |
| hard | 12 | 0.528 | 0.500 | 0.528 |

In bm1 the T3 difficulty label goes with the answer (easy is almost all "different", medium is almost all "same"). So this table mostly shows that every arm leans toward "different": the donor said "same" only 34% of the time and got only 28% of the true-"same" items right. Per family and per label tables: out/tables_T3_test.md, out/tables_T4_test.md.

## Examples looked at (examples.py, donor seed 0, T3 test)
- Right (5): four `sat` / `absdist` pairs where the clamp constant or the multiplier differs (for example `c*2` vs `c*3`, or a flipped `<`). All correctly called "different" with P(same) of 0.01-0.02. One filter-chain vs loop rewrite correctly called "same" (0.86).
- Wrong (5): `sort().reverse()` vs `sort((p,q)=>q-p)` (truly the same) called "different" (0.03). Two filter-filter pairs that differ only on the input `[0]` (`x<0` vs `x<=0`, `!==1` vs `!==0`) called "same" (0.89-0.97). A `trap` pair that differs only when p = -503 called "same". A max-reduce vs `s[0]` (a min) on empty or sorted lists called "same" (0.99).
- The labels and grader look right on every example checked. The errors are real model errors: it reacts to how the code looks, not to what it computes.

## Honest limits
- The training data is tiny (T3 266 items, T4 100) and bm1 splits by generator family, so every test family is new. AR2 had about 700 training items from the same generator as its test. That is the most likely reason the AR2 gain disappears here. This is an explanation, not a tested claim.
- Dev is small (70 / 34 items) and the dev pick is noisy: dev about 0.6 but test 0.43-0.52 for every arm.
- Only one small setting grid (2 settings, picked on T3 dev). T4 reused the same setting without its own grid.
- There is no counterexample or bug-input output, so a full bm1 score was not possible by design.
- The result: on real bm1 T3/T4 the frozen donor reading gives no measurable help (all gaps under 2 SE, and the donor arm is slightly below the others).

Files: PASS_LINES.md, prep.py, extract.py, pca.py, model.py, train.py, analyze.py, examples.py, queue_*.sh, chain_T4.sh, out/*.json, out/tables_*.md, out/answers_*.jsonl, logs/.
