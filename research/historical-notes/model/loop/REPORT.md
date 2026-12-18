# M4: the first full model loop (thinker + checker in rounds) on big programs (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session read out/summary.txt: matches.)

## Summary
1. FIRST END-TO-END RUN OF THE NEW MODEL: root concept = behaviour table from READ only (never the code); each round over ALL open concepts: realise small ones, cut big ones with proposed CHILD SPECS (value tables), checker keeps only exact compositions, counter-example loop, final judge.
2. Big 40 (26-40 nodes, 45 s cap): loop 12/40 right, 0 WRONG; whole-wish builder same harness 9/40; perfect-cut ceiling 36/40.
3. The learned child-spec head matters: random proposal order 6/40 vs trained 12/40; true cut ranked first in 77% of held-out concepts (random 4.9%).
4. Better on big, WORSE on small/medium (3-11: 19 vs 22; 12-25: 8 vs 10): it cuts what the old builder realises in one go.
5. 24 of 28 big failures are "out of time" (45 s; longer caps not tested).
6. 0 WRONG in every run and set.
7. Child specs that can be read from the output work (lcat splits, list items, record fields, if with a small condition); arithmetic and big conditions are weak.
8. Pass lines: L2, L3, L5, L6 PASS; L1 (>= 18) and L4 (+4) FAIL.
9. Limits: settings chosen on ~12 held-out toy programs (bucket numbers a little optimistic; big 40 clean); head uses tables only (not statements, not the graph transformer); structure of training graphs came from the generator; parallel simulated in one thread.

## Files (model/loop/)
cuts.ts, head.ts, train_head.ts, loop.ts, common.ts, summ.ts, run_final.sh, PASS_LINES.md, t1/, out/ (summary.txt, examples.txt).
`node train_head.ts 6`; `sh run_final.sh`; `node summ.ts`; trace: `REAL=8 CAP=45000 TRACE=1 node loop.ts big40 EX 27 40 40`.
