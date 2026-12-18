# SP2: broad pretrain, then a new self-play (2026-11-25 night)
(Written by a helper agent; saved by the main session. Main session re-read summary lines: start 51.3, pretrain 51.0, control 53.0, new self-play 49.7.)

## Summary
1. NEGATIVE: the new self-play did not beat the replay control (49.7 vs 53.0); the broad pretrain did not help (51.0 vs 51.3) and raised accepted-wrong answers (4.4% vs 2.8% of accepted).
2. The unambiguity gate WORKS as a tool: 20-26% of composed tasks were ambiguous at 6 rows; with added rows, almost no wrong-but-fits samples remained.
3. But gated tasks were TOO HARD: 86-90% solved 0 of 8, so almost no learning signal.
4. The old-style self-play again shrank tasks (8.2 -> 4.9) and was worst (47.3).
5. No-pool loop: WRONG 0 for every net; right 119-130 (within noise).
6. Pretrain had little real data (44 real concepts, 118 library items) and no primitives or SUM sort (vocabulary mismatch).
7. Next try: tune task difficulty so 25-40% are edge tasks; much more real data (D1 is making it).
Files: model/sp2/ (PASS_LINES.md, sp2lib.py, out/, loop/).
