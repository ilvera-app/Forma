# Pass lines for splitter_v2 (written BEFORE the final test run; not to be changed after)

Written 2026-11-22 after training all models and after the held-out check on val8 only.
`python splitter2.py run data_k2 test` had never been run when this was written.

Setup: library = pieces up to 2 parts (only the 6 leaves x, y, 0, 1, 2, 3). Training = wishes of programs up to 8 parts
(25% of 8-part wishes held back = val8, shallowest depth d* 2-3). Test = 200 sampled wishes each of 10, 11, 12, 13, 14, 15 parts
(never trained on; d* 2-7). d* = shallowest possible depth, from the exact oracle in world.ts (agrees with the engine on every test wish).
Models: hand-A (hand-made features, labels = all shallowest splits), raw-A (conv net on the raw child grids; chosen as THE raw model
on val8 before the test: 100% solved, 1.3% slips, better than the raw MLP), hand-C / raw-C (same, trained on taste labels =
shallowest AND fewest parts). k=1 = one proposal per wish, no going back. Val8 reference: hand-A k=1 100%, raw-A k=1 100%.

0. WRONG = 0. Every returned program of every variant and size gives exactly the wish, checked with BOTH core.ts evaluators
   (behavior, behavior2) in verify.ts. Any wrong program = FAIL of everything.

A. DEPTH (hand-A k=1)
A1. Test set really is deep: at least 20 test wishes each with d* = 4, 5 and 6.
A2. Flat with depth: solve rate in every d* bucket that has >= 20 test wishes (sizes 10-15 pooled) >= 95% (val8 100% minus 5 points).
A3. Per level: fatal slips (a pick after which some child can no longer be built in the levels left) <= 2% of the nodes
    at every level that has >= 50 nodes.
A4. Few checks: median checks on test15 <= 1/5 of the engine median on test15.
A5. Shallow: median (program levels - d*) on solved wishes <= 1, on every test size.

B. NO HAND FEATURES (raw-A k=1)
B1. Solve rate in every d* bucket with >= 20 test wishes >= 95%.
B2. Solve rate on every test size >= hand-A k=1 rate on that size minus 5 points.
B3. Same as A3 for raw-A.

C. TASTE (hand-C and raw-C, k=1)
C1. No loss in solve rate: on every test size, hand-C >= hand-A minus 2 points, and raw-C >= raw-A minus 2 points.
C2. Smaller: mean (parts / best parts at the shallowest depth) on solved test wishes (10-15 pooled) <= 1.05,
    and lower than the matching A model.
C3. Shallow: mean (levels - d*) on solved test wishes (10-15 pooled) <= 0.25.
