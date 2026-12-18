# TX2 pass lines (written 2026-12-07 BEFORE any feature was computed and before any look at the 454 pair labels)
All designs are PROPOSALS. Seeds fixed (20261207). Sandbox: code is only PARSED (TypeScript parser), never run here.
Discovery data: night3/a rewrites (original + accepted rewrites, same behaviour checked there) + night2/a pool twin pairs
(t3 same-450-probe classes; the 184 pd-edge-battery-verified pairs marked "tier A"). Any package that is also a repo in tr/c is REMOVED from discovery.
Test data: tr/c pairs_verified.jsonl (454 pairs, 147 repos). Direction sign is learned only on train repos (grouped 5-fold by repo, 20 repeats).
Features = open vocabulary (every feature seen in >= 20 discovery programs; nothing pre-chosen as an "axis"). No step counts (we do not run code): efficiency is only static proxies. Honest gap.
D1 data: >= 800 discovery groups/pairs and >= 150 packages. Else: say FAIL.
S1 stability (two disjoint halves of PACKAGES): of the top 10 directions of half A, >= 7 have |cosine| >= 0.7 with some direction in top 30 of half B. Control: half B with feature columns permuted must give <= 1.
P1 per-direction (top 100 discovered directions): "predictive" = held-out repo-grouped accuracy, repo-bootstrap 95% lower bound > 50%, AND Holm-adjusted p < 0.05 against the label-flip null (2000 flips).
   PASS if >= 3 predictive directions AND best one >= 60%. Direction is "shorter-like" if |corr| with token-count difference >= 0.7 over the 454 pairs.
   Report also how many predictive directions are NOT shorter-like.
P2 joint model on the first k=30 discovered coordinates (logistic, no intercept, antisymmetric): PASS if accuracy lower bound > 50% AND beats "shorter" (58.3% of non-tie) and the model "shorter + 30 random directions" by >= 3 points, with paired repo-bootstrap lower bound of the difference > 0.
   Controls that must hold: shuffled-sign (random before/after swap) accuracy in 45-55%; random 30 directions (Gaussian in the same vocabulary; also 30 top between-program PCA directions) are reported.
P3 many dimensions: discovered at k = 10, 30, 100, 300 vs random same k. PASS if (acc(100) - acc(10)) >= 3 points with paired lower bound > 0, AND discovered beats random at k=100 by >= 3 with lower bound > 0. Plateau = first k where next k adds < 1 point. If it fails say FAIL.
H hand check: 10 most predictive directions x 5 example pairs each, named in plain words by me. PASS if >= 7 of 10 get a clear plain name that is not "size/shorter". 
OVERALL: the question "can taste dimensions be discovered from data" is YES only if S1, P1 (with >= 2 not-shorter-like predictive directions), P2 and H all pass. If only shorter-like directions predict, the verdict is "only shorter emerges".
Drop rule: if P1 and P2 and P3 all fail, drop unsupervised discovery from identical-behaviour variation as a route to taste.
