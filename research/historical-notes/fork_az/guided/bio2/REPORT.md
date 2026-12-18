# BIO2 report: beliefs about data and sources (2026-12-08). Plain words.
One seed (1). Intervals: bootstrap over packages. Pass lines: PASS_LINES.md (written before any number). Code: bel.py (model), run_*.py. One design change after seeing numbers: the first source layer (v1, simple shrinkage) was too weak in the recovery test; v2 (Bayesian per-package reliability, settings learned without labels) replaced it. Both are reported.

## Short verdict
Beliefs help, but only partly. They do NOT reach the pass lines for finding bad units (AUC) and they do NOT help the picker/gate. They DO give calibrated probabilities and save checking effort. The "source is bad" idea works weakly in real data. Fake twins (false twin claims, 40% of the bad units) are almost invisible to cheap evidence.

## World and labels
14,871 stored units. Truth = quarantined in PROVE2 (1,112 = 7.5%). Population B = units PROVE1 had NOT quarantined (the "found later" ones, 1.4% bad). Cheap evidence only: package/repo/version/deps, the stored fingerprint (1,863 recorded outputs), twin groups (copies counted once), same-name neighbours, source-text lint (Date/random/locale), length. No fresh checks, no quarantine, no trust level, no original-package diff.
Belief U = label-free (Dawid-Skene style: lint evidence fixes what "bad" means; other evidence tables learned from it; per-package reliability learned by empirical Bayes). Belief S = same, with a 10% audited seed (labels). Calibration: isotonic, fit on train packages, scored on other packages (grouped 5-fold).
An honest early failure: plain EM with all evidence drifted to a wrong cluster (mean belief 43% when 7.5% bad; AUC 0.60). Only anchoring on lint fixed it.

## Results (population A = all units; B = not PROVE1-quarantined)
| model | AUC A | AUC B | precision lowest-belief 5% (A; base 7.5%) | bad found by checking lowest 10% (A / B; random 10%) |
|---|---|---|---|---|
| U belief, label-free (v2) | 0.699 [0.646,0.757] | 0.814 [0.769,0.854] | 58.3% | 42.8% / 58.7% |
| U without source layer | 0.668 [0.612,0.727] | 0.820 [0.782,0.854] | 51.0% | 40.7% / 53.6% |
| U v1 (simple source layer) | 0.718 [0.667,0.771] | 0.796 | 56.0% | 43.0% / 57.7% |
| S belief, 10% audit seed | 0.796 [0.751,0.834] | 0.885 [0.838,0.919] | 60.5% | 49.9% / 74.3% |
| B1 recorded probes only (supervised trees) | 0.755 | 0.764 | 54.5% | 44.2% / 51.5% |
| B2 PROVE1 trust level | 0.22 (wrong way: it knows quarantine) | 0.623 | 3.6% | 3.6% / 20.4% |
| B3 package popularity | 0.47 | 0.50 | 7% | 9% / 10% (random) |
| lint only (supervised) | 0.674 | 0.832 | 61% | 44% / 74% |
| reference: supervised trees, all cheap evidence (NOT the claim) | 0.890 | 0.862 | 74% | 64% / 74% |
Controls: shuffled evidence AUC 0.494 (good: nothing left). Shuffled provenance (units moved to random packages): 0.675, the source gain disappears (U 0.699 -> 0.675, unit-only 0.668). Copies counted twice: 0.697 vs 0.699 (no difference).
Lift (U, A): checking the lowest 1% / 5% / 10% / 20% finds 12% / 39% / 43% / 50% of all bad units; on B: 37% / 53% / 59% / 67%. So verifying only the lowest 10% by belief costs 10% and catches 43% (5.9x of random 10% on B, 4.3x on A).
Source layer: U gain +0.032 AUC [+0.019,+0.046] on A; on B -0.005 [-0.025,+0.015]; with the audit seed 0.000 [-0.013,+0.014] (lint already says it).

## Calibration
After calibration on train packages: ECE 0.003 [0.003,0.010] (U), 0.004 [0.003,0.013] (S10); slope 0.98 / 0.94. Before: 0.046 / 0.073. Caution: 94% of units sit in the lowest bin (observed 4.8% bad), so ECE is small partly for that reason; middle bins are noisy (n 14-130). The probability of "bad" for the top group is real (0.86-0.95 observed). Calibration needs labels from other packages.

## Contradiction detector (immune signal)
Planted faults = the 3,080 real PROVE1 mutants (11 families, real code). Rule D1 = "differs from its class on the recorded probes", D2 = "new clock/random/locale token". No tuning, so every family is held out. Recall: D1 69%, D1 or D2 85.6% (cmp 93, dropcall 97, flaky_date 99, flaky_rand 98, guard 91, off 95, state_after 51, state_cache 99, state_prev 89, subdomain 77, subdomain_hard 65). False alarms on unmutated copies: 0 (by construction: identical). That is the easy case (the new piece claims a class).
Real case (no claimed class): "name-neighbour contradiction" flags 6.7% of units; precision 9.4% (base 7.5%): almost nothing. Lint flags 4.7% with precision 65%, recall of bad 41% (72% of clock/random/tz/replay bad). Real clean false-alarm rate of (contradiction or lint) 8.3% -> precision at 7.5% arrival of faults 46% (17% at 2%). Real false-twin units (449): found only 4-15% by any cheap rule; top-1% belief finds 0 of them. So false twins need real fresh-input checks. FAIL of P7 (real setting).

## Belief-aware gate (SYS2)
Belief of the committed piece (unsupervised, no wish label; 2,447 old pieces have none) added to the 18 gate features; gate trained on E only; same rules. Control reproduces SYS2 (T1 29.4%, wrong 4.4%).
At wrong<=5%: T1 success +1.8 [-0.4,+4.0], wrong +2.2 [+0.6,+4.1] (worse); T2 +0.3 [-1.0,+1.5]; T3 +1.7 [+0.6,+2.8] but shuffled belief gives the same +1.7 [+0.7,+2.8]. At wrong<=10%: T1 +0.4 [-1.2,+2.1], wrong 0.0; T2 -0.3; T3 -0.2. Result: no proven gain. FAIL. (Reason I think, untested: the gate already has trust gate + battery; only 4,117 of 10,968 E commits have a belief.)

## Recovery after a corrupted source
Real bad-heavy packages (21, >=30% bad): after revealing 0/1/3 failures, within-package AUC 0.66 / 0.67 / 0.66 (no gain); share of remaining bad siblings inside the global lowest-5% 46% / 48% / 57% (small rise).
Planted: a clean package (130 usable, no lint signal) fully corrupted; after k verified failures the share of the remaining corrupted units reaching the lowest-5% group: k=1 0.2%, k=3 6.8%, k=5 21.6% (precision 100%); half corrupted: 1.4% / 5.4% / 16%, precision 75% / 32% / 16%. Forced "fragile source" setting (kappa 0.5, a proposal): 0% / 3.7% / 15%: no better. Controls: shuffled provenance 1.1% at k=3; clean package after 3 passes: 0 false alarms. So belief revision goes in the right direction and is clean, but is far too slow (P9 needs 60% at k=3). Reason: the learned prior says packages are mostly good (mean 2%), so three failures out of 12 do not move enough.

## Pass lines
P1 FAIL (U 0.70 / S 0.80 vs 0.80; beats supervised probes B1 by -0.06 / +0.04, line +0.05). P2 PASS (58% vs 22.5% needed). P3 PASS (ECE 0.003, slope 0.98). P4 PASS (43% / 59% at 10%). P5 FAIL as written (0.675 > 0.55: the line was badly made; unit evidence carries the signal; the shuffled-evidence control 0.49 is clean and the source gain does vanish). P6 PASS on A only (+0.032), not on B, not with seed. P7 FAIL (planted easy case recall 86% / precision 100% is by construction; real false alarm 8.3%, false twins 4-15%). P8 FAIL. P9 FAIL.

## What this means
1. The owner's idea (hold beliefs, update by evidence) is right for ranking cost: check the lowest-belief 10% and you catch ~43% (A) / 59% (B) of bad units, and the probabilities are calibrated. A 10% audited seed lifts it to 50% / 74%.
2. Most of the signal is simple: clock/random/locale use in the source and weak recorded probes. The source reliability layer adds little (+0.03 AUC) and recovery after a corrupted source is slow.
3. False twin claims (40% of bad) are the real hole: more twin support is even slightly worse (units in big same-fingerprint groups are bad more often: 16-18% vs 5%). Only checks on new inputs find them.
4. Using beliefs in the picker gave nothing proven.

## Limits
One seed; labels come from PROVE2 itself (residual error 0.44%); lint is cheap but was part of how PROVE1 found clock/random units, so U is partly rediscovering that; hyper-settings chosen without labels but the choice to anchor on lint was made after the first failure; planted faults in real mutants only visible at the recorded-probe/lint level; recovery planted at label level (cheap evidence unchanged); no original-package, br1 test evidence or licence fields used (not stored per unit; licence missing); no Python units; old-pool pieces have no belief.
Files: bio2/res_main2.json, res_main.json, res_recover.json, res_contra_planted.json, run_gate.log, run_main.log (v1), recover_k05.log.
