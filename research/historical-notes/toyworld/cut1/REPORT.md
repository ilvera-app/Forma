# cut1: cut a big wish into small boxes first? (2026-11-23 night)
(Written by a helper agent; saved by the main session. Main session re-ran `node rep.js` for C0a, C1r4, C1r6, C1r6bm, C2a: all match.)

## Summary
1. Baseline (learned pieces + edge questions): big 40: 8/40 (20%), 0 WRONG; fresh 41-60: 4/40.
2. ORACLE cut (ceiling; boxes cut from the old program's shape, only tables given): region 4 nodes 15/40 (37.5%), region 6 12/40, region 10 9/40. 0 WRONG. Pass line (>= 60%) FAILS.
3. KEY FINDING: almost every failed program died on ONE TINY box of 3-8 nodes, e.g. mul(x,y), div(n,n), mod(x,x), sat("a",add(y,x)), whose table is exact. The builder times out on them (depth 21).
4. Box build rate: size <= 3: 95%, 4-5: 94%, 6-7: 75%, 8+: 65%. Program success = product over ~8-12 boxes: about 30%.
5. So cutting works ONLY as far as tiny boxes are near 100%. At 99.9% per box, 12 boxes give 98.8%.
6. Learned cut (wish-only): 8/40 = no gain (the size head hardly asks to cut).
7. Extra: bank match + oracle region 6: 17/40 (42.5%); hidden 55/60. 0 WRONG everywhere; edge questions removed the old control-char case.
8. Pass lines P1 P3 P5 FAIL; P2 P4 P6 PASS.

## Files (toyworld/cut1/)
PASS_LINES.md, cut.ts, cutrun.ts, gen_c.ts, run_c.ts (MODE=c0|c1|c2, RS, CUTT, CONT), arm2.sh, rep.js, failshape.ts, results/.
