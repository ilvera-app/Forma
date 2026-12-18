# CONF2 pass lines (written 2026-12-09 BEFORE any CONF2 number; I know only CONF1 results)
Question: do input sets chosen by CLASS KIND reach >= 70% false-twin class recall at <= 10 inputs on leave-package-out (split A), false alarms <= 5%?
Data: CONF1 outputs (6,110 units x 2,345 inputs, reused) + NEW kind banks (typed + string inputs), all 6,110 units run on them (node --permission, same runner logic, 2 procs BelowNormal).
Kind classifier: label-free, from function name words, source features, and probe-output types (share of probes that throw / undefined / boolean / echo input / equal upper/lower). Rule-based (R) and small learned (L, trained on R-kinds of other packages = weak labels; no false_twin label used).
Selection: greedy cover per kind; train classes weighted 1 if they share a kind with the test class, alpha otherwise (alpha fixed a priori = 0.25; also alpha=0 pure kind, alpha=1 = kind-blind). Candidates = old pool + new banks. Training only on classes sharing no package (A) / no function name (B) with test fold, as CONF1. Same folds as CONF1.
k in {5,10,20}.
D1 (main): kind cover, split A, k<=10: class recall >= 70% and false alarm <= 5% (of non-false-twin classes). Also report B. FAIL if A < 70.
D2 (alternative): unit-level, population B (units PROVE1 missed): lift10 >= 60% AND AUC >= 0.85 for belief + structure + conflict, 5 folds grouped by package. FAIL otherwise.
D3 (drop rule): kind banks must beat RANDOM banks of equal k by >= +8 points recall, paired bootstrap above 0, AND beat the kind-blind cover (alpha=1) over the same candidates by >= +3 points (interval above 0) and beat SHUFFLED-KIND (kinds permuted among classes) cover. Otherwise: "kind banks tie control", dropped.
D4 (ceiling): report recall of all candidates (old+new) and of new banks only; false alarm at ceiling.
D5 (SYS2 gate test): only if D1 passes.
Controls: random inputs (50 draws), kind-blind cover, shuffled-kind cover, shuffled labels AUC, shuffled conflict in the unit model, kind classifier accuracy vs hand-checked sample.
Honesty: I designed the banks after reading CONF1's list of missed classes (isUrl, isEmail, isJWT, isPort...), so banks are in-sample for the family names; split A (packages unseen) and B (names unseen) test only selection, not bank design. Reported as a limit.
No line moved after a number.
