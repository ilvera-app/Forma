# AR2: token-level Q-Former bridge on the frozen WHOLE donor (2026-11-28)
Frozen whole Qwen2.5-Coder-0.5B, per-token states of layers 5/9/13 (PCA 512), Q-Former 4 queries per graph node, concept-graph core with 4 refinement rounds, ~2.7M trainable. Own mini-benchmark (toy list language, 18 ops, <=5 steps), graders checked by running code. Arms: donor / scrambled weights / hand features.

| family (seen+comp) | donor | scrambled | hand |
|---|---|---|---|
| T1 code -> program form | 0.827 | 0.353 | 0.609 |
| T1 unseen code style | 0.177 | 0.003 | 0.060 |
| T2 examples -> program | ~0.01 | 0 | 0 (plain search: 0.87) |
| T3 same/different | 0.775 | 0.625 | 0.622 (majority 0.597) |

- FIRST time the donor's knowledge clearly helps: T1 z=16 vs scrambled, T3 z=4.8. Cause: full token states with order (pooled vectors threw it away).
- FAIL: T2 (inferring from examples), unseen styles, refinement rounds give +0.004 (no gain).
- Caveats: toy tasks made by the helper, not bm1/real migrations; seeds 1-3; supervised only.
Details: out/tables.md, PASS_LINES.md.
