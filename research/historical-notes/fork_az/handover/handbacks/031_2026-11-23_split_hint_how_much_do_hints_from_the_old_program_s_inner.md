time: 2026-11-23T03:20:13.566Z
source: agent-a1e97ff0f478856f9.jsonl
(helper output, saved verbatim; not owner text)

# split_hint: how much do hints from the old program's inner parts help? (2026-11-23)

## Summary (10 lines)
1. Built new folder toyworld/split_hint/. split2's builder is used unchanged and extended by a subclass. Hints are value tables only: no text, no position, no idea name.
2. Big programs (data1 test, sizes 26-40): built 11.0% with no hints (H0), 15.9% with H1, 20.7% with H2, 36.6% with H3. Test set = every 2nd of split2's 163, so 82 programs (time limit). In the last two bullets of this list, H0 is split2 re-run on these 82.
3. The hints gave the structure, not only help. Programs built at H3 that share a subtree of 5 or more nodes with the old program: 90% (27 of 30). At H0: 33% (3 of 9).
4. Hidden 180: built 85.6% (H0), 87.8% (H1), 90.6% (H2), 90.0% (H3). Small gain. Structure copied rate: 17.5% at H0, 24.7% at H3.
5. WRONG: 0 at every level on both sets. Own-wish failures: 0. Hint placeholders left in a final program: 0.
6. Every hint is built as its own sub-wish from the rows, never pasted. Built programs are different text, but often have the old shape.
7. Pass lines: PASS P1, P2, P3, P6, P7, P9, P10. FAIL P4 (H3 36.6% vs 50%), P5 (H1 is 1.4x H0, not 2x), P8 (copied rate 2.7x H0, line was at most 2x).
8. Even H3 builds only 36.6% of big programs. 63% still can't (mostly size budget 31, no legal move 12, out of time 6).
9. Cost: more time per program on test (mean 12.1 s at H0, 14.1 s at H3, because more programs are tried at depth). Fewer checks per program (1323 to 718).
10. Re-run: `sh run_final.sh` in toyworld/split_hint (about 31 min, 4 processes).

## Tables
Test = data1 test, 82 programs (46 / 29 / 7 in sizes 26-30 / 31-35 / 36-40). WRONG is 0.0% in every row. "Copied" = share of BUILT programs whose final text shares a subtree of size >= 5 with the old program (bound names normalised). Own-wish fails 0 and leaks 0 in every row.

| level | built | can't | checks med/mean | ms mean | copied (>=5) of built | copied of all | only-this-level vs H0 |
|---|---|---|---|---|---|---|---|
| H0 test | 11.0% (9) | 89.0% | 1500 / 1323 | 12129 | 33.3% (3/9) | 3.7% | - |
| H1 test | 15.9% (13) | 84.1% | 1095 / 1049 | 15212 | 76.9% (10/13) | 12.2% | +4, -0 |
| H2 test | 20.7% (17) | 79.3% | 971 / 947 | 16281 | 82.4% (14/17) | 17.1% | +9, -1 |
| H3 test | 36.6% (30) | 63.4% | 746 / 718 | 14082 | 90.0% (27/30) | 32.9% | +22, -1 |

Per size at H3: 26-30 37.0% (17/46), 31-35 34.5% (10/29), 36-40 42.9% (3/7). At H0: 8.7% (4/46), 13.8% (4/29), 14.3% (1/7).

Hidden 180 (60 per size class):

| level | built small 3-5 / mid 6-8 / big 9-12 | built ALL | can't | WRONG | checks med/mean | ms med/mean | copied (>=5) of built | vs H0 |
|---|---|---|---|---|---|---|---|---|
| H0 | 95.0 / 83.3 / 78.3 | 85.6% (154) | 14.4% | 0 | 3 / 212 | 94 / 3034 | 17.5% (27/154) | - |
| H1 | 96.7 / 83.3 / 83.3 | 87.8% (158) | 12.2% | 0 | 3 / 138 | 96 / 2593 | 23.4% (37/158) | +7, -3 |
| H2 | 96.7 / 88.3 / 86.7 | 90.6% (163) | 9.4% | 0 | 3 / 130 | 97 / 2482 | 24.5% (40/163) | +12, -3 |
| H3 | 95.0 / 88.3 / 86.7 | 90.0% (162) | 10.0% | 0 | 3 / 123 | 95 / 2348 | 24.7% (40/162) | +11, -3 |

Mean "largest shared subtree / old size" over built programs: test H0 0.13, H1 0.19, H2 0.25, H3 0.29. Hidden 0.42 to 0.46 at every level (small programs often equal the old text even without hints: 48 of 154 built at H0 are identical to the old program).

## Examples (test, built only with hints; OLD = old program, NEW = final built program)
- OLD `cat(cat(cat(cat(s," "),s),cat(cat(s,s),cat(s," "))),cat(cat(slice(s,3,-1),slice(s,-1,1)),sat(s,1)))`. NEW is the same except the two slices swapped (13 nodes shared). Same shape, rebuilt piece by piece, still exactly right on judging.
- OLD `if(or(lt(y,x),false),[cat(sat("-",y),sat("a",x)),sat(sat("a",x),y)],[sat("a",y),sat(" ",x)])`. NEW `if(lt(y,x),[cat(sat("-",y),sat("a",x)),sat(sat("a",y),x)],[sat("a",y),sat(" ",x)])`. The builder dropped the dead `or(...,false)` and swapped an equal pair: it is free, not a copy.
- Not copied, 3 of the 30: OLD `lcat([slen(cat(t,"")),slen(sat(s,2))], ...)` became a program of size 46 (old 27) with different conditions. Hints do not force the old shape; here the hints were used loosely and the result is bigger.

## Pass lines (written before the final run; see PASS_LINES.md)
- P1 own-wish failures 0: PASS. P2 WRONG 0 on test at all levels, at most 1% on hidden (0): PASS. P3 no hint variable left: PASS (0 leaks).
- P4 H3 test built >= 50%: FAIL (36.6%).
- P5 H1 test built >= 2x H0: FAIL (15.9% vs 11.0%, 1.4x).
- P6 monotone on test (9, 13, 17, 30): PASS.
- P7 hidden H3 >= H0: PASS (90.0% vs 85.6%).
- P8 test copied rate at H3 not above 2x H0: FAIL (90.0% vs 33.3% = 2.7x; H0 has 9 built so the test set is used for this line). On hidden it would be 1.4x.
- P9 rows add up, can't reasons visible: PASS. P10 about 31 min, 4 processes: PASS.

## What this means for the owner's decision (neutral)
- Hints help a lot on big programs, and more the more inner parts are given: 11% to 37% built from H0 to H3. They help only a little on the small hidden programs (86% to 90%).
- The extra built programs are mostly the ones whose old shape was given: copied-shape rate goes from 33% to 90% of built programs. So the gain is largely the hints carrying the old structure; the builder only partly "re-thinks" it (largest shared piece about 29% of the old program size at H3, so it is not a full copy).
- Part of "copied" is expected: an exact table for a sub-part has few small ways to build it. H0 also shares small pieces (>=3 nodes) 100% of the time on test, so only the >=5 line separates the levels.
- Even with all inner tables, 63% of big programs still fail. The hints did not fix the builder's size limits or its search.
- Each READ must now record a table per inner part, which is exactly the thing the owner said should not be mapped; whether that fits "we don't map anything" is the owner's call.

## Limits
- Test is 82 programs, not 163 (every 2nd of split2's list), because of time. H0 here is 11.0% (9/82); split2 had 8.6% on all 163 (same code, different subset and PC load). Small counts: 9, 13, 17, 30 built; differences H0 to H1 are within noise (4 programs).
- Hints that use a lambda variable of the old program (bodies of map/filter/fold) are not given; only sub-expressions that depend on the program's inputs alone. H2/H3 therefore offer about 5.6 / 9.8 tables per big program on average (hidden: 1.2).
- Hints with fewer than 3 care rows or fewer than 2 different values on them never match a child wish; constant tables are dropped (leaves cover them). Hint-fill tried only the 2 smallest matching hints per child wish.
- H1 and H2 skip size-1 parts; H3 uses size >= 3 (as asked).
- "Structure copied" is exact subtree equality (names normalised); a rewritten equivalent shape counts as not copied. The no-hint control is H0 in the same harness.
- Hint tables are computed on the current wish rows (they grow with counter-examples). Hints are exact old behaviour on those rows: a real READ could only give this if it could execute the old sub-parts.
- The hint pool on the test set means the builder knows the table for the old root's children: same information H0 lacks; no model was retrained.
- Timing on a shared PC.

## Files (C:\Users\ilver\Desktop\AI\toyworld\split_hint\)
PASS_LINES.md, hintgen.ts (builder subclass: hint pool, hint-first move ordering, hint bank entries, own sub-wish per hint, no self-use), run_h.ts (runner, structure-copy measure), summarize_h.ts, run_final.sh, results/ (fin{0..3}_{test,hid}_0.jsonl with full old and built program text, logs, dev runs).

## Re-run
`sh run_final.sh` (about 31 min: 4 levels in parallel, test then hidden), then `node summarize_h.ts fin`. Single level: `HL=3 TSTEP=2 node run_h.ts test fin3 0 1 163 2` with `MS=20000 BUDGET=1500 KS=1,2,4,8 FACTORS=1.5,2.2,3.5,6 VARIANT=s2`.

