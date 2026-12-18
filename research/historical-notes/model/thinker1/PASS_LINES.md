# M5 thinker v1 pass lines (written BEFORE any held-out evaluation; never changed after)
Data: REAL concept graphs (model/spec/out toy, long30, long100, real, eff) + EXTRA repo graphs made with the same code and new seeds
(model/thinker1/gen/gen_more.ts: long30x seeds 301-340 train / 401-412 held-out, long100x 311-326 train / 411-416 held-out). Nothing in held-out is in train (new seeds / the spec split).
TRAIN = spec train + extra train, minus a VAL part (toy every 8th, eff every 8th, real every 10th, last 4 long30x, last 2 long100x). VAL only picks the REUSE threshold. Held-out is run once at the end.
HELD-OUT = spec held-out (toy 151 big programs sizes 26-40, long30 2, long100 1, real 14, eff 12) = "H"; extra held-out repos (long30x 12, long100x 6) = "HX".
Test views: for every depth l, all concepts at depth l are TARGETS (their cut and children are hidden), all deeper concepts are removed, all shallower ones are visible. Every concept is a target exactly once. No statements dropped (except the ADD test: 50% dropped, fixed seed).
Pooled numbers = toy + long30 + long100 + eff (H + HX where the text says so). `real` is reported on its own (its spec text names the op: easy and leaky).
Models: FULL = typed graph edges (parent, child, sibling, ancestor, descendant, uses/used-by, library). NOEDGE = every concept sees only itself. DENSE = v0 style (every concept sees every concept, one untyped relation). Same size, same data, same steps, same seed.
v0 (model/thinker) cannot read these graphs (it is built on interim programs); DENSE is the v0 architecture on the real graphs, and is called "v0-style" in the report.

Metrics
- CUT = joint top-1: the model says "leaf or cut" (NK head) and the right op (CUT head if it says cut, REALISE head if it says leaf). Also reported: split-only and op-given-true-split.
- ADD = top-1 proposed statement (among those not already visible) is a TRUE statement of the concept (one of its mined statements). Baseline: frequency of statements given the out type.
- CHILD-SPEC = for every target with children, with the TRUE op given: for each child, set of its statements (sigs) at threshold 0.5: micro F1, and child out type + child size bucket accuracy. Baselines: frequency by (op, slot); copy the parent's statements.
- CHILD-TABLE = children's exact tables on the parent's rows from a bank of candidate columns (see report). Domain: held-out concepts whose op does not bind a variable (not let/map/filter/fold/bind/do/steps/when) and all children <= 4 nodes ("small-children").
  exact = every child column equals the true column; composes = the parent's own cut applied to the chosen columns gives the parent's table on ALL rows (checked by the real core1 evaluator).
- REUSE = pairwise: each target is "reuse function X" (top-1 callee over the legal candidates = functions of lower level) or "none". Threshold on (best score - none) chosen on VAL for precision >= 90%. Precision = correct reuse / predicted reuse over ALL targets of held-out repo graphs; recall = correct reuse / all call targets.
- CONFIDENCE = AUC of the joint CUT correctness.

Pass lines (all must hold as written; a miss is reported as FAILED)
P1 CONTEXT (the main question): FULL beats NOEDGE by >= 5 points (absolute) on pooled CUT joint top-1 OR on pooled CHILD-SPEC statement F1, on the mean of 2 training seeds. (Also reported: FULL vs DENSE.)
P2 CUT: FULL pooled joint top-1 >= frequency baseline (op prior given out type and depth) + 10 points.
P3 REALISE: FULL top-1 op on leaf targets >= 1.3 x the frequency baseline.
P4 ADD: FULL top-1 true-statement rate >= the type-conditioned frequency baseline + 5 points.
P5 CHILD-SPEC: FULL statement F1 >= best baseline + 5 points.
P6 CHILD-TABLE: small-children stratum, FULL head: composes on all rows >= 50% AND exact >= 40% AND exact >= 1.3 x the best baseline.
P7 REUSE: recall >= 60% at precision >= 90% on held-out repo graphs (H + HX pooled), threshold from VAL. Also reported: the same for NOEDGE, DENSE and the match-features-only baseline.
P8 CONFIDENCE: AUC >= 0.75 and the most confident half is right >= overall rate + 5 points.
P9 NO WRONG-WAY CHECK: where a head is used with a checker (composes), a failing proposal is simply rejected; no pass line, reported.
