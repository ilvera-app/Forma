# JEPA-1: meaning predictor vs words on Lean T5 (closed mode, 13 candidates)

Saved by main (subagent could not write REPORT.md). Numbers verified from out/results.json.

| arm | dev (55) | test (129) |
|---|---|---|
| A name overlap (= bm1 baseline) | 0.09 | 0.15 |
| B raw cosine, Qwen block 8 | 0.44 | 0.50 |
| C words, full Qwen log p | 0.51 | 0.38 |
| D meaning, MLP+SIGReg block 12 | 0.38 | 0.32 |
| D2 = D on shuffled pairs | 0.09 | 0.12 |
| E Lean checks top-3 of C | 0.71 | 0.64 |

P1 FAIL (D-B = -0.18, SE 0.049). P2 PASS (D-D2 = +0.20, SE 0.050). P3 PASS (check@3 0.64, from C).
Check@3 on test: B 0.65, C 0.64, D 0.56, D2 0.26, A 0.25. Oracle any-candidate 0.94.
Cuts: 2000 pairs, 128 tokens, blocks 1-13 for vectors. No module overlap with T5 dev/test. Lean grader = bm1's, unchanged; arm A reproduces bm1.
Lesson: the trained meaning head learned something (beats shuffled) but loses to raw donor vectors. Guess top-3 + Lean check lifts T5 from 0.15 to 0.65 with no training.
