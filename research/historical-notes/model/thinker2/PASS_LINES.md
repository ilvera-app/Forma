# M8 thinker v2 pass lines (written BEFORE any held-out number and BEFORE the final loop runs; never changed after)

## What is built
Part 1 (model): thinker v1 code (graph transformer + heads), retrained on OLD train (spec + long30x/long100x) + NEW data train (model/data, 134k concepts, minus every 25th graph = D2VAL).
Held-out: H = spec held-out (toy/long30/long100/eff; "pooled"), HX = long30x/long100x held-out, D = model/data held-out (300 graphs, never trained on). thinker1's own numbers are re-measured on the same sets with the same code (ops it never saw are skipped for it and said so).
Learning curve: 10% / 30% / 100% of the NEW train graphs (old train always in), same steps, same seed, same code.
Part 2 (source): CUT/NK head of the thinker picks the op + child count; a skeleton library MINED FROM TRAIN (not hand-written) gives the cut shape; the generative child head (model/data head.ts, stage 1 + reranker) generates the child columns; the checker keeps only cuts that compose on all rows.
Part 3 (loop): copy of loop3. LEARNED-ONLY = hand-written inverse search OFF; leaves by realiser (small enumerator + tiny model). COMBINED = same + hand inverse search ON as fallback.
The loop has tables, not mined statements: the thinker used in the loop is trained/evaluated "table-only" (statements hidden); this is said in the report.

## Pass lines
Q1 CUT: FULL pooled joint top-1 on H (toy+long30+long100+eff, thinker1 63.9%) >= 70%.
Q2 CURVE: pooled CUT top-1 (H + HX + D, all targets) at 100% data > at 30% > at 10% (strictly, each step >= +1 point).
Q3 VS THINKER1: on D, 100% model CUT joint top-1 >= thinker1 (same items) + 5 points.
Q4 CHILD-SPEC: statement F1 on H_pooled >= 80.0% (thinker1 78.7%).
Q5 REALISE: top-1 op on leaf targets, H_pooled >= 90% (thinker1 89%).
Q6 REUSE (thinker1 P7 again): recall >= 60% at precision >= 90% on held-out repo graphs (threshold from VAL).
Q7 PROPOSAL SOURCE (offline, items of model/data held-out "small" stratum, checked by composing on all rows): the combined source (thinker op + mined skeleton + generative child head) gives >= 1 composing cut in its first 20 proposals for >= 40% of items.
L1 WRONG = 0 in every final loop run (learned-only, combined, every set).
L2 LEARNED-ONLY loop (inverse OFF), big 40, 45 s: built >= 12 (M4 level).
L3 COMBINED loop, big 40, 45 s: built >= 22 (loop3 level).
L4 LEARNED SHARE: in the combined loop on big 40, builds in which the hand-written inverse search made no leaf are >= 50% of all builds. (Count and rule are reported; learned-only builds are also counted.)
L5 BUCKETS (combined, 45 s): h3-11 >= 22, h12-25 >= 12, h26-40 >= 11 (loop3's numbers; 24 programs each).
Words: PASS only if met as written; otherwise FAIL. No "partly".
