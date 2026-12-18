# split_hint: how much do hints from the old program's inner parts help? (2026-11-23)
(Written by a helper agent; saved by the main session. A MEASUREMENT for an owner decision, not a design change.)

## Summary
1. toyworld/split_hint/: split2's builder extended by a subclass. Hints = value tables only (no text, position, or idea name).
2. Big programs (data1 test, sizes 26-40, 82 programs = every 2nd of split2's 163): built 11.0% (H0 no hints), 15.9% (H1 root's children), 20.7% (H2 depth <= 2), 36.6% (H3 all parts size >= 3).
3. The hints largely CARRY THE OLD STRUCTURE: built programs sharing a subtree of >= 5 nodes with the old program: 90% (27/30) at H3 vs 33% (3/9) at H0.
4. Hidden 180: built 85.6% (H0), 87.8% (H1), 90.6% (H2), 90.0% (H3): small gain. Copied rate 17.5% -> 24.7%.
5. WRONG 0 at every level on both sets; own-wish failures 0; hint placeholders left 0.
6. Every hint is built as its own sub-wish, never pasted: different text, often the old shape.
7. Pass lines: PASS P1, P2, P3, P6, P7, P9, P10; FAIL P4 (H3 36.6% vs 50%), P5 (H1 1.4x H0, not 2x), P8 (copied rate 2.7x H0, line 2x).
8. Even at H3, 63% of big programs still can't (size budget 31, no legal move 12, time 6).
9. Cost: test mean 12.1 s (H0) -> 14.1 s (H3); fewer checks (1323 -> 718).
10. Re-run `sh run_final.sh` (about 31 min, 4 processes).

## Tables
Test (82 programs; WRONG 0 in every row):
| level | built | can't | checks med/mean | ms mean | copied (>=5) of built |
|---|---|---|---|---|---|
| H0 | 11.0% (9) | 89.0% | 1500 / 1323 | 12129 | 33.3% (3/9) |
| H1 | 15.9% (13) | 84.1% | 1095 / 1049 | 15212 | 76.9% (10/13) |
| H2 | 20.7% (17) | 79.3% | 971 / 947 | 16281 | 82.4% (14/17) |
| H3 | 36.6% (30) | 63.4% | 746 / 718 | 14082 | 90.0% (27/30) |
Hidden 180: H0 85.6% (copied 17.5%), H1 87.8% (23.4%), H2 90.6% (24.5%), H3 90.0% (24.7%); WRONG 0.
Mean largest shared subtree / old size: test 0.13 (H0) -> 0.29 (H3); hidden 0.42-0.46 at every level.

## Examples
- OLD `cat(cat(cat(cat(s," "),s),cat(cat(s,s),cat(s," "))),cat(cat(slice(s,3,-1),slice(s,-1,1)),sat(s,1)))`: NEW the same except the two slices swapped (13 nodes shared).
- OLD `if(or(lt(y,x),false), ...)`: NEW `if(lt(y,x), ...)` (dead `or(...,false)` dropped, an equal pair swapped).
- 3 of 30 not copied: e.g. a program of size 46 (old 27) with different conditions.

## What this means for the owner's decision (neutral)
- Hints help a lot on big programs (11% -> 37%), little on small ones (86% -> 90%).
- The gain is largely the hints carrying the old structure (copied-shape 33% -> 90% of built); the builder only partly re-thinks it (largest shared piece about 29% of the old size).
- Even with all inner tables, 63% of big programs still fail: hints do not fix the builder's search limits.
- Recording a table per inner part is close to what the owner said should not be mapped; whether that fits "we don't map anything" is the owner's call.

## Limits
82 programs (small counts 9/13/17/30; H0 vs H1 within noise). No hints for lambda bodies. Small/constant hint tables dropped; only 2 smallest matching hints tried per child. "Copied" = exact subtree equality. Hint tables exact on current rows (a real READ must execute old sub-parts). Shared PC timing.

## Files (toyworld/split_hint/)
PASS_LINES.md, hintgen.ts, run_h.ts, summarize_h.ts, run_final.sh, results/.
