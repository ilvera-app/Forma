# R5 PASS LINES (written 2026-11-24 BEFORE any final run; never changed)
Data: model/real4/out/split_repo_train.json (train) and split_repo_heldout.json (10 whole repos never seen: change-case, chroma-js, colord, d3-array, d3-format, d3-interpolate, ... = the list in real4). Also split_file_* for ONE comparison with R3.
Numbers = mean over 3 seeds. No names, paths or code are features (same rule as R3).
Twin (concept level) = a held-out concept whose (input/output types + level + set of statement signatures) equals a train concept. NO-TWIN = the rest. Honest number = NO-TWIN on unseen repos.
Frequency baseline = the best of R3's two frequency baselines (overall frequency, frequency by output type + arity), tuned on the train validation part, same items.
Data curve = 25% / 50% / 100% of the real train graphs (random graphs, seeded), same held-out.

SHARPEN (R3 models: MLP on types + k shown statements + graph neighbours; predict the other statements)
- S1: k=1, 100% train, NO-TWIN, unseen repos: model F1 >= best frequency F1 + 10 points.
- S2: k=2, same: model F1 >= best frequency F1 + 10 points.
- C1: data curve, NO-TWIN k=1: F1(100%) >= F1(50%) + 2 points.
- C2: data curve, NO-TWIN k=1: F1(50%) >= F1(25%) + 2 points.
- N1: file split (the R3-comparable one), 100%, NO-TWIN k=1: F1 >= 61.6 + 2 (61.6 = R3's number on its 90 new concepts; sets differ, said so).
USES (which functions of its own repo a held-out function calls; pool = all functions of that repo; held-out repos only)
- U1: recall >= 40% at precision 40% (mean over seeds, 100% train).
- U2: model best-F1 >= the best non-learned baseline (random, type match) best-F1 + 10 points.
- U3: data curve: recall at precision 30% rises 50% -> 100% by >= 2 points.
KIND / REJECTS (unseen repos, 100% train)
- K1: KIND from blurry input (types + table, no statements): accuracy >= majority + 15 points AND every kind's recall >= 50%.
- K2: REJECTS: F1 >= frequency + 10 points (all unseen-repo concepts with a rejects statement).
M10 WHOLE-PROJECT GRAPH MODEL (zoom denoising code of m10, trained on real train only, SHARPEN head: blurry node showing 1-2 statements; predict hidden ones; fixed held-out states)
- M1: NO-TWIN unseen repos, 100%: top-1 hit rate >= frequency top-1 + 10 points.
- M2: NO-TWIN unseen repos, 100%: per-concept F1 >= R3-MLP no-twin F1 (S1 run, k=1) - 2 points (graph model not worse than the small MLP).
- M3: data curve, NO-TWIN F1: 100% >= 50% + 2 points.
A line is PASS only if met exactly. A miss is FAIL, reported as FAIL.
