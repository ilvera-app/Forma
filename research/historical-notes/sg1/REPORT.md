# SG1: transplanted donor blocks as our core vs controls (2026-11-28)
Test fold 3: 825 graphs (code/math/func/reason), 3 seeds per arm, 4 core sizes. Score = mean AUC over targets.

| core size (M params) | transplant | random init | scrambled | small MLP (no core) |
|---|---|---|---|---|
| 1.19 | 0.700 | 0.721 | 0.719 | 0.724 |
| 2.98 | 0.705 | 0.725 | 0.719 | 0.724 |
| 13.62 | 0.702 | 0.733 | 0.730 | 0.724 |
| 32.61 | 0.673 | 0.672 | 0.674 | 0.724 |

- Transplant is WORSE than random at sizes 1-13M (by 2-3 points, >3 SE), equal at 32M; a plain MLP is never beaten by the transplant.
- Less data (25%/50%) makes the transplant even worse vs random (0.672 vs 0.686, 0.689 vs 0.712): no data-efficiency gain.
- Refinement rounds: no gain (r3-r1 about +0.003).
Verdict: cutting donor blocks into our core destroys the knowledge. Contrast AR2: the WHOLE frozen donor read per token clearly helps (T1 0.83 vs scrambled 0.35).
Details: out/results_f3.md.
