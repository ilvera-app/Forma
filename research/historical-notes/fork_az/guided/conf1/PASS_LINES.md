# CONF1 pass lines (written 2026-12-09 BEFORE any CONF1 number; I only saw group counts: 14,871 units, 6,110 in 1,351 same-fingerprint classes, 207 classes / 449 units with the false_twin label, 0 false twins among singletons)

Question: can a CHEAP and ADAPTIVE conflict test (few fresh inputs per twin class) find false twins?
Ground truth: PROVE2 quarantine reason "false_twin" (449 units, 207 classes). Class = group of units with the same stored fingerprint (>=2 members). Class label = has >=1 false_twin unit. Unit label = false_twin unit.
Data: ONE new run of all 6,110 class members on a NEW input pool (gen3 new seed + fresh() new seed + new literal sample = 2,100 inputs, none equal to PROVE2's seeds), fixed random + fixed clock, UTC, node --permission as PROVE2 runner3. Strategies are then simulated on the output table (cost = number of inputs run per class; also member-runs = inputs x class size).
Detection rule: flag class when two members differ on any chosen input. Unit flagged when it differs from its class majority output on a chosen input.
False alarm = flagged class that has NO false_twin label (some may be real undiscovered splits: reported separately).
Ceiling = full pool (2,100 inputs). If ceiling recall < 90% the table is reported as a limit.
Strategies: RANDOM k (mean of 50 draws), BATTERY (hand-made: fixed category list, label-free), ACTIVE (label-free adaptive: candidate pool subset, greedy diversity + source-feature rules, run order sequential, stop at first disagreement), LEARNED picker (GBM on class-source x input features, trained on other packages only), SEQUENTIAL (stop early; cost = avg inputs actually run).
k in {3,5,10,20}.
Splits: (a) grouped 5-fold by package component (classes sharing a package or copy are in the same fold), (b) leave-name-family-out (5-fold grouped by function name). Labels of the test fold never used to pick inputs or tune thresholds. Seed 1. Intervals: bootstrap over classes (and over package components for AUC).

## Lines
C1 (main) At k<=10 inputs per class: class-level false-twin recall >= 70% at false alarms <= 5% (of non-false-twin classes) for the best non-random strategy, on both splits. Wilson/bootstrap interval lower bound reported. FAIL if only one split passes.
C2 (alternative) class-level AUC >= 0.85 on held-out packages for a conflict score (structural features and/or disagreement) for "class has false twin".
C3 (vs random) Best strategy must beat RANDOM with the same k by >= +8 points recall (at matched false alarm, which is almost the same since both only flag on a real disagreement) with paired bootstrap interval above 0. Else DROP ("ties random inputs").
C4 (vs full check) report recall(k)/ceiling and cost ratio.
C5 Structural features only (no running): class AUC >= 0.75 held-out, else report as no help.
C6 Integration with BIO2 belief (unit level, A = all units, grouped by package, out-of-fold): AUC gain >= +0.03 with interval excluding 0, AND lift (bad found in lowest-belief 10%) gain >= +5 points. Leak test: conflict computed with the unit's own label never used (labels only for training on other folds); shuffled conflict control must give gain <= +0.005.
C7 SYS2 gate: with conflict score of the committed piece as extra gate feature, at wrong<=5% T1/T2/T3: wrong commits at fixed success down >= 1 point or success +2 with interval above 0; shuffled control no gain. (Only if the gate code can be run on CPU in the budget.)
Controls: shuffled class membership (members from random other classes of similar size: false alarm rate must be ~ the same as real non-ft classes' rate if the test is only flagging real differences; sanity), label shuffled AUC ~0.5, random inputs.
Any miss is FAIL with the number. No line moved after a number.
