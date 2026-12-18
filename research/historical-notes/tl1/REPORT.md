# TL1: think loop (in-between results) (2026-11-25)
(Written by a helper agent; saved by the main session.)
## Summary
1. Think loop = keep the net's program shape, compute the TABLE a wrong sub-part must produce (subgoal, by exact probing), look it up in a pool of small pieces, check on all rows.
2. 1000 proxy items: 80.0% vs sketch-and-fill 76.5% (+3.5, paired SE 0.6, real); size >= 8: +5.8; wins 35, loses 0; WRONG 0 for both.
3. Equal-time line fails on the strict reading (1.13x mean, due to a few overruns; with the cap it is faster).
4. Two-step plans solved 0; the learned blur predictor gave no gain: the gain is exact subgoal probing + the checker, not learning.
5. Real migration functions not measured (mg2 language not supported in this engine).
Files: tl1/ (tl.ts, out/, PASS_LINES.md).
