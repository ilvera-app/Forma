time: 2026-11-23T21:02:12.670Z
source: agent-af4fcf6f5d7fad189.jsonl
(helper output, saved verbatim; not owner text)

# cut1: does cutting a big wish into small boxes first fix big programs? (2026-11-23)

## Summary
1. Baseline C0 (propose1 PROP=both, edge questions on, 20 s / 1500 checks): big 40 right 8 and 8 of 40 (20%), 0 WRONG. Fresh 41-60: 4 of 40. Hidden 60: 47.
2. Oracle cut C1 (ceiling), big 40: region 4 = 15/40 (37.5%), region 6 = 12/40 (30%), region 10 = 9/40 (22.5%). 0 WRONG. Pass line P1 (>= 60%) FAILS.
3. Smaller regions are better, but the best C1 is far below 60%. Region 6 on fresh 41-60: 6 of 40 (15%).
4. Why C1 fails: every failed program died on ONE box, nearly always a small one, 3-8 nodes. Examples: mul(x,y), div(n,n), mod(x,x), sub(-1,x), sat("a",add(y,x)), neg(sub(x,sub(-1,x))), fold(l,10,(a0,e0)=>sub(a0,e0)).
5. Box build rate falls with size. Region 6: own size <=3 233/245 (95%), 4-5 211/224 (94%), 6-7 87/116 (75%). Region 10 boxes of 8 or more: 31/48 (65%).
6. Program success is about the product of box rates. Boxes per program: region 4 = 12.1, region 6 = 8.1, region 10 = 5.7. Many boxes at 90-95% each gives roughly 30%. So cutting helps (20% to 37.5%) but only to the limit of per-box reliability.
7. Builder note: the box wishes carry edge-question rows (NaN, Infinity, -0). Small arithmetic boxes still wander to depth 21 and time out (cause not proven; see Limits).
8. C2 learned cut (cut plan first, best-first over plans, every cut checked, then build every box): big 40 right 8 and 8 (C0 8 and 8), so 1.0x, P3 FAILS. Fresh 41-60: 4 of 40 (same as C0). Hidden 60: 48 (C0 47). 0 WRONG in every run.
9. The learned size head says about 7.6 for a 28-node wish, so it hardly cuts. T=10 = no cut at all. With T=4 the last plan has about 2.1 boxes and 1.2 plans are tried. T=2.5 gives 7/40. C2 is mostly C0 with extra bookkeeping.
10. Extra (not a pass line): with BANKMATCH=1 (a bank piece that meets the whole wish ends the branch), C0 gets 11/40 (27.5%) and C1 region 6 gets 17/40 (42.5%), 0 WRONG. Hidden 60 with C1 region 6 + bank match: 55/60. Bank match fixes part of the tiny-box failures.

## Design
- C0: propose1's builder (PROP=both) with edge questions (edgegen.ts, EDGEV=2) and judge3 added. Same model (W2D3).
- C1 (measurement only): lets in the old program are inlined. The program is cut top-down into regions of about S own nodes (S = 4, 6, 10); lambda bodies stay inside their region. Each hole is a closed subtree and becomes a child box. A box wish = params plus its hole variables as inputs, the old subtree's value table on the wish rows as the wanted output. Region code is never shown to the builder. Each box is built with the normal builder, then boxes are composed by substitution. The 20 s and 1500 checks are shared by all boxes of a program per round. Round and edge-question loops as in C0. CONT=1 builds the other boxes after a first failure (3 s each, statistics only).
- C2 (wish-only): best-first search over cut plans. A cut = one generator move: the learned picker gives the composing idea; the learned cut/map proposers plus the bank give the child tables. Each cut is checked (kernel joint check) before use. A box is cut again while the learned size head says it is bigger than T (T=4 here, chosen because T=10 never cuts). Penalty = sum of rank indexes; at most 40 plans. A complete plan: build every box with k=1,2,4; a failed box kills the plan and the next plan is tried.
- HONEST: the "model trained on train programs only" is the existing picker, size head and cut/map scorers. I trained NO new model for cuts. Child tables come from candidate families (lcat/cat cut point, map source list, if with bank condition, bank siblings), not free predicted values. This is a limited implementation of the proposal, not ExeDec.

## Tables (right per bucket; WRONG 0 everywhere)
| arm | 3-11 (hid) | 12-25 (hid, only 5 progs) | 26-40 | 41-60 |
|---|---|---|---|---|
| C0a | 44/55 (80%) | 3/5 | 8/40 (20%) | 4/40 (10%) |
| C0b | – | – | 8/40 | – |
| C2a (T=4) | 45/55 (82%) | 3/5 | 8/40 | 4/40 |
| C2b (T=4) | – | – | 8/40 | – |
| C2c (T=2.5) | – | – | 7/40 | – |
| C1 region 4 | – | – | 15/40 (37.5%) | – |
| C1 region 6 | 24/28 (partial; 85.7%) | 1/2 | 12/40 (30%) | 6/40 (15%) |
| C1 region 10 | – | – | 9/40 (22.5%) | – |
| C0 + bank match | – | – | 11/40 | – |
| C1 region 6 + bank match | 51/55 (92.7%) | 4/5 | 17/40 (42.5%) | – |

Cause of "can't" on big 40:
- C0: out of time 25, no legal move 7.
- C1 region 6: a box out of time 25, whole program out of time 3.
- C2a: out of time 26, no legal move 4, too deep 2.

Failing-box root ideas, C1 region 6, 25 failing boxes: if 5, lcat 3, fold 2, sat 2, mul 2, and 1 each of div, le, neg, slice, lget, map, mod, sindex, rec, filter, sub.

Hidden 60: C0a 47, C2a 48. Curve (41-60 divided by 3-11): C0 0.125, C2 0.122. Not flatter.

## Examples
- C2 cut that worked: test_11-9, size 28. Plan: root lcat, then 7 boxes with predicted sizes 1 to 3.3, each built in under 40 ms, 7 expansions.
  - OLD: lcat(lcat((let t0=[{a:2,b:s}] in map(t0,e1=>e1)), (let t0=[...] in t0)), map([slen(s),slen(s)], e0=>{a:e0,b:s}))
  - NEW: lcat(lcat([{a:2,b:s}],[{a:2,b:s},{a:0.5,b:s}]),[{a:slen(s),b:s},{a:slen(s),b:s}])
- C2 worked but built odd code: test_9-25, 7 boxes. One box took 17 s and the result has a long lcat(...[],[],[]...).
- C2 failures:
  - test_0-0: 11 plans, 166 expansions, then "known fail". Its box is fold(l,true,(a0,e0)=>eq(e0,e0)).
  - test_0-32: 3 boxes. One box (pred 2.8, sat(sat("a",x),y)) timed out in 19 s.
- C1 failure: the old program test_12-33 has a box sat("a", add(y,x)). Its table is exact, and the builder still timed out at depth 21.

## WRONG
None, in all runs (C0, C1, C2, bank-match arms). The edge questions removed the old control-char case.

## Pass lines (PASS_LINES.md, written before the final runs)
- P1 C1 big 40 >= 60%: FAIL (best 37.5%; 42.5% with bank match).
- P2 C1 WRONG = 0: PASS.
- P3 C2 >= 2x C0 in both runs: FAIL (8 and 8 vs 8 and 8).
- P4 C2 WRONG = 0: PASS.
- P5 curve flatter: FAIL.
- P6 hidden 60 within 3: PASS (48 vs 47).

## Answer to "why does H3 fail 63%"
In my C1 it was NOT because boxes are too big. It was one or two tiny boxes per program that the builder cannot make: 25 of the 28 programs that failed in region 6 died on a box of 3-8 nodes. With about 8 boxes per program and a 90-95% box rate you get about 30%. I did not run the split_hint H3 setup myself, so "same cause there" is a likely guess, not proven.

## Limits
- 40 programs per set, noise about +-3. The two C0 runs are identical (8 and 8), so they are likely not independent runs. The two C2 runs differ only slightly.
- Hidden 60 has only 5 programs in 12-25, so that bucket is unreliable. Hid runs were made only for C0a, C2a, C1 r6 and C1 r6+BM.
- C1 uses the old program's region shape, so it is an upper bound.
- Not tested: time per box instead of shared time. Not tested: whether bank-match failures are only about NaN/Infinity rows (a guess).
- In C1 boxes are built smallest first and stop at the first failure unless CONT=1, so the per-box rate counts only boxes tried.
- C2's stop threshold T was chosen by one smoke test, then 4 and 2.5 were compared on big 40 only. C2b and C2c have no hidden or fresh data. The C2bm run was killed for the process limit.
- Bank match arms are single runs, not part of the pass lines.

## Files (all in C:\Users\ilver\Desktop\AI\toyworld\cut1\)
- PASS_LINES.md
- cut.ts (region tree, compose), cutrun.ts (box builder), gen_c.ts (C2 plan search), gen_p.ts, run_c.ts (MODE=c0|c1|c2, RS=, CUTT=, CONT=)
- arm2.sh, chainA.sh to chainD.sh
- rep.js, failshape.ts, qs.js, t_cut.ts, t_fail.ts
- results/ (tags C0a, C0b, C0bm, C1r4, C1r6, C1r6bm, C1r10, C2a, C2b, C2c, Q1c1)

Re-run (each about 6-7 min for big 40 with 2 procs):
- C0: sh arm2.sh C0a 2 test fresh hid
- C1: MODE=c1 RS=6 CONT=1 sh arm2.sh X 2 test
- C2: MODE=c2 CUTT=4 sh arm2.sh X 2 test
- Add BANKMATCH=1 for the bank-match arms.
- Tables: node rep.js TAG
- Failing-box shapes: node failshape.ts C1r6 6

All my processes have been killed.
