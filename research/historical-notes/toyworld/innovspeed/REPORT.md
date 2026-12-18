# innovspeed round 1: honest speed baseline + 4 speed experiments (2026-11-23 night)
(Written by a helper agent; saved by the main session. Not re-run by main; "identical" claims come from cmpres.cjs runs in its folder.)

## Baseline (1 core, quick bench, fixed budget 1500)
- Small (3-11): 6/10 built, median 0.32 s per built program; each failure burns 40-42 s.
- Mid (12-25): 4/10 built, median 5.2 s per built; failures 28-56 s.
- ~36-40 checks/s; ~34 network passes per check.
- vs an LLM (ROUGH GUESS, no source: small function 1-3 s): when we succeed, small ~5x faster, mid about equal; counting failures ~10x SLOWER per success.
- Distance to 10,000x: solved small ~1,500x too slow; whole set ~100,000x too slow.

## Experiments
- E1 network 4 inputs per pass: 1.2-1.26x, IDENTICAL (0/20 differ). KEEP.
- E2 8 per pass: no better. DROP.
- F1 budget 1500 -> 400: wall 4.1x (small), 3.6x (mid); built the same 6/6, 4/4, WRONG 0 (changes results only for failures). Unproven beyond 10 per bucket.
- F2 tiered budget (small 40, mid 320): 19.5x small, 4.1x mid; same built. Proposal.
- Evidence: every solved program in saved runs needed <= 311 checks.

## Honest total
Tuning gives ~10-30x on the bench (mostly from failing fast) but solved-program speed only ~2-4x. The 10,000x gap needs a DIFFERENT approach: far fewer checks per program, not faster checks.
