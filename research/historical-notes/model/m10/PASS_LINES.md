# M10 pass lines (written BEFORE any M10 model number and before the final runs; never changed after)

## What is built
ONE graph model over a WHOLE project (all functions of a repo graph in one input), every concept shown at a chosen SHARPNESS:
0 blurry (1-2 statements, no table), 1 medium (statements, no table), 2 sharp (statements + table); a concept whose cut is known shows the cut and has its children present, a concept whose cut is hidden is a "frontier" concept (children absent).
Trained by ZOOM DENOISING: random states = coarse-to-fine frontiers (global depth / per-function depth / random stops) + whole subtrees blurred back into one concept + a sharpness mix. Heads as thinker2 (CUT op, REALISE op, NK, CONF, CHILD-SPEC) and SHARPEN (= the ADD head: the next statements of a blurry/medium concept). REUSE head is NOT trained in M10.
Same trunk code as thinker2 (graph transformer, numpy). d=64 and d=128, same data, same steps, same seed.
Data: model/data held-out graphs (299 repo-kind "layer" graphs, 30-100 concepts) + long30/long30x + long100/long100x held-out (74-85 and ~280 concepts) + UNIONS of held-out layer graphs (4, 10, 20 parts = ~240, ~600, ~1200 concepts; parts do not call each other: a stress test, said so). model/real/out graphs only if they exist in time.
Diffusion test: start = function roots only, 2 random statements each, no table. Per round every open concept gets its top-2 not-yet-rejected (op, #children) proposals; every concept gets SHARPEN statements (threshold 0.5); kept cut -> children appear blurry. A concept gets 3 attempt-rounds, then a visible "cannot". Sharpness grows with age: round 1 blurry, 2 medium, 3 sharp (table).
SIMULATED CHECKER (said plainly): a cut/op is kept only if (op, #children) equals the RECORDED cut; a statement only if it is in the recorded tested set. Never keeps a wrong thing, but also rejects other cuts that might compose. The real TS composes-check is not wired in M10.
Sequential = same budgets, one concept at a time depth-first, one model call per attempt over the whole graph; only that concept is sharpened, a finished concept is sharp.

## Pass lines
A1 CUT, d=128 beats d=64 by >= 2.0 points: pooled (layer + long30 + long100 held-out, fixed zoom states, all sharpness levels) CUT joint top-1 (op + leaf/non-leaf), d=128 >= d=64 + 2.0.
A2 SHARP LEVEL KEEPS QUALITY: best model, CUT joint top-1 on sharp-level frontier concepts, pooled >= 64.0% (thinker2 on its D set).
A3 SHARPEN: best model, top-1 of the ADD head hits a hidden true statement for >= 80% of blurry concepts (pooled).
A4 CHILD-SPEC: best model, child statement F1 (all levels, pooled) >= 80.0%.
B1 RECOVERY: best model, parallel diffusion on the 299 held-out layer graphs, at the end: share of true cuts kept >= 70% AND share of true leaves realised >= 70% (counted over ALL true concepts, also those under a concept that failed).
B2 ROUNDS vs SIZE (the key curve): median R_last (last round that kept something) of the largest natural bin (long100, ~280 concepts) minus that of the smallest layer bin (<= 45 concepts) is < log2(size ratio) (about 2.6 rounds); and the same for the union bins up to ~1200 concepts vs the smallest bin: < log2(ratio) (about 4.7 rounds).
B3 ACCURACY FLAT: cut share and leaf share of the long100 bin and of every union bin are each >= the smallest bin's minus 3.0 points.
B4 PARALLEL = SEQUENTIAL: on the same projects (40 layer graphs + the long30/long100 held-out graphs), parallel cut share and leaf share are each >= sequential's minus 1.0 point.
B5 SPEED: sequential model calls / parallel rounds >= 5 on projects with >= 80 concepts.
B6 SHARPEN HELPS: parallel with SHARPEN on vs off (everything else same): cut share on layer held-out higher by >= 1.0 point.
B7 CHECKER CONTROL: random proposals (uniform over nk x op, same budget) keep <= 5% of the true cuts; independent recount of all kept items against the recorded graph: 0 differences.
B8 d=128 vs d=64 in the diffusion: d=128 cut share >= d=64 + 2.0 points on the layer held-out set.
Words: PASS only if met as written; otherwise FAIL. No "partly".
