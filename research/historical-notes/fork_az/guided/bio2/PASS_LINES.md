# BIO2 pass lines (written 2026-12-08 BEFORE any belief number; I had only seen PROVE2/REPORT numbers, file layouts and counts)

Question: can the system keep BELIEFS about units and sources, updated by evidence, find bad units without the expensive full check, and give calibrated P(correct)?

World: 14,871 G2 units (JS). GROUND TRUTH "bad" = unit quarantined in prove2/export/trust_prove2.json (full PROVE1+PROVE2 verification). Base rate 7.5% (1,112). "NEW-bad" = bad in PROVE2 but not quarantined by PROVE1 (196 of 1,118 overall): the harder, later-found set.
CHEAP evidence (allowed): provenance (package, author, repo, version, deps, extraction path, #units of package), the recorded stored fingerprint (1,863 recorded outputs), twin groups by stored fingerprint and by package copy-family, name neighbours, static source lint (Date/random/locale/timer/this tokens), length. NOT allowed as cheap: fresh-input checks, replay in a fresh process, original-package differential (T2), quarantine/flags/class_id/t2_status/trust levels (these ARE the labels or come from the verification).
Belief model is UNSUPERVISED (Dawid-Skene style EM, no labels). Labels are used only (a) to calibrate on TRAIN packages and (b) to score on TEST packages. Split: grouped 5-fold by package (seed 1; a package never in train and test). Also a unit-split variant (shows the package-leak effect; labelled as such).
Baselines: (B1) recorded probes only (features from the stored fingerprint alone), (B2) PROVE1 trust level T0+/T1 (only usable on the NEW-bad question, where PROVE1-quarantined are removed), (B3) package popularity (#units, #deps), (B4) shuffled provenance (package labels permuted) and shuffled-evidence control, (B5) copies counted twice. Reference (not the claim): supervised boosted trees on the same cheap features, grouped CV.

## Lines
P1 AUC (population A all units): belief >= 0.80 and beats best of B1,B3 by >= 0.05 with bootstrap-over-packages 95% interval excluding 0.
P2 Precision in the lowest-5% belief >= 3x base rate (>= 22.5%).
P3 Calibration after calibration on train packages: ECE (10 bins, test folds) <= 0.03; reliability slope in [0.8,1.25].
P4 Verification saved: verify only lowest-belief 10%: catches >= 35% of bad units (random 10%). Same on NEW-bad population (population B = not PROVE1-quarantined): >= 20%.
P5 Shuffled-provenance control: AUC <= 0.55 (else a leak is in the code).
P6 Source model matters: belief with the per-source reliability layer beats the same model without it (unit-only) by AUC >= +0.02, interval excluding 0.
P7 Contradiction detector (stored-output level planted faults: 4 families; thresholds tuned on 2 families, third+fourth held out): precision >= 80% at recall >= 50% on held-out family at false-alarm <= 1% of clean units; on real audit false_twin units: precision in top 1% flagged >= 3x base. (Faults are PLANTED IN STORED OUTPUTS, not real code mutants: real mutants would need a new node run. Stated limit.)
P8 Belief-aware gate (system2 gate with belief as extra feature, gate trained on E only): at the same pre-registered rule (wrong <= 5% on held-out E) T1 success gain >= +2.0 points with paired bootstrap interval above 0, or wrong-commit at fixed success down >= 1 point; T2/T3 reported. Control: shuffled belief must give no gain. Leak: belief of a piece is computed without any label of the wish/target; belief unsupervised.
P9 Recovery: plant a corrupted package (all its units wrong in ways cheap evidence cannot see); after the first k=3 verified contradictions, >= 60% of the remaining corrupted units of that package are in the lowest-belief group of the whole pool at precision >= 80% (vs random and vs no-source-layer control). Real version: for real bad-heavy packages, AUC of siblings after k=1,3 revealed failures.
Controls: shuffled provenance, copies-twice, no-source-layer, random verification order, clean package (false alarm after k passes must stay < 5%).
Seed 1 for everything (one seed; intervals = bootstrap over packages). Never round a failure into a pass.
