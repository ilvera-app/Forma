# BIG1 pass lines (written 2026-12-08 BEFORE any BIG1 model number; I had only read data shapes, not run any model)
Sources: R=454 refactor pairs (human chose "after"), B=bug pairs (fix = after; the 1,012 pairs of E6), K=my 127 decisive rulings (not the owner's), V=VERIFIED outcome pairs (two candidates that agree with the wish on its 20 examples; one is right on 1,232 hidden inputs, one is not; exact label, no human).
Not built (no usable data or too small): efficiency pairs (87 pairs only), repo-consistency pairs, real-human intent evidence (BR1 does not exist; BR2 is a simulated person), trace-net predictions (str2/str3), trust level. Reported as NOT RUN, not counted.
Ties (equal score) count 0.5. Intervals: 95% bootstrap over groups (repo / package / target library).
D1 data: V >= 3,000 pairs from >= 100 different target libraries; R, B, K as given.
J1 JOINT TEXT PANEL beats "shorter": leave-source-out on R: accuracy >= 65% AND lower bound above the "shorter" rule on the same pairs.
J2 JOINT beats LENGTH-ONLY model (same training, 2 features) by >= +5 points with paired interval above 0, on at least one human source (R or B or K), leave-source-out.
J3 shuffled-label control within 45-55% for every reported arm.
T1 TRANSFER: a model trained ONLY on V (exact labels) gets on R, B or K: lower bound > 50% AND beats length-only trained the same way.
V1 VERIFIED PICKS: on T1+T2 wishes (frozen, held-out libraries) that are ambiguous (>= 1 right and >= 1 wrong tied candidate), top-1 right-rate of the joint model >= 85%, and >= twin+vote +2.0 points with interval above 0.
S1 SHAPE: listwise or set-of-candidates beats pairwise-difference model on V picks by >= +2 points, interval above 0.
A1 ABLATION: a family "carries information beyond length" only if dropping it (or adding it to length) changes held-out accuracy by >= 2 points with interval above 0.
Never round a failure into a pass: a miss is written FAIL even by 0.1.
