time: 2026-12-08T21:31:30.176Z
source: agent-a1dedbde70a4a874f.jsonl
(helper output, saved verbatim; not owner text)

BIO2 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\bio2\REPORT.md (plain words). Pass lines: bio2\PASS_LINES.md, written before any number. Milestone appended to fork_az\MASTER.md. No other folder was changed.

**Verdict.** Beliefs help partly. They give calibrated probabilities and a cheaper way to find bad units. They fail the AUC line, the contradiction detector, the gate and the recovery lines.

**Setup.**
- Truth is the PROVE2 quarantine: 1,112 of 14,871 units are bad (7.5%).
- Population B is the units PROVE1 had not quarantined. Only 1.4% of them are bad, so they are the units found later.
- Cheap evidence only:
  - provenance (package, repo, version, dependencies)
  - the stored fingerprint
  - twin groups, with copies counted once
  - same-name neighbours
  - source lint for Date, random and locale use
- The belief model is label-free: a Dawid-Skene style EM anchored on the lint evidence, plus a per-package reliability layer with settings learned without labels.
- I also built an S variant with a 10% audited seed, which does use labels.
- Calibration is isotonic, grouped 5-fold by package. Seed 1, bootstrap over packages.

**Two failures along the way.**
1. Plain EM drifted to a wrong cluster: mean belief 43% when the real rate is 7.5%, AUC 0.60. Anchoring on lint fixed it.
2. The first source layer was too weak in the recovery test, so I replaced it with a Bayesian per-package version. I made that change after seeing numbers, and the report says so. The v1 numbers are reported too.

**Results.** U = the label-free belief. S10 = the variant with the 10% audited seed.

| | AUC, all units | AUC, units PROVE1 missed | precision in lowest-belief 5% (base 7.5%) | bad found by checking the lowest 10% (all units / later-found) |
|---|---|---|---|---|
| U | 0.699 [0.646,0.757] | 0.814 | 58% | 43% / 59% |
| S10 | 0.796 | 0.885 | 60% | 50% / 74% |

- Baselines (AUC, all units):
  - recorded probes only (supervised trees): 0.755
  - package popularity: 0.47
  - PROVE1 trust level: useless, because it already knows the quarantine
  - supervised trees on all cheap evidence, as a reference only: 0.89
- Lift for U: checking the lowest 1%, 5%, 10% and 20% finds 12%, 39%, 43% and 50% of bad units. Random checking finds the same share as the share checked.
- Calibration: ECE 0.003 [0.003,0.010] and slope 0.98 after calibration (0.046 before). 94% of units sit in the lowest bin, which flatters ECE, and the middle bins are noisy.
- Controls:
  - Shuffled evidence gives AUC 0.494.
  - Shuffled provenance removes the source-layer gain.
  - Counting copies twice makes no difference.
- The source layer adds only +0.032 AUC [+0.019,+0.046] on all units. On later-found units it adds -0.005, and with the audit seed it adds 0.000.

**Contradiction detector.**
- The planted faults are the 3,080 real PROVE1 mutants across 11 families. No tuning was done, so every family is held out.
- Rule "differs from the class on the recorded probes, or has a new clock/random/locale token" has recall 85.6% overall. Per family it ranges from 51% (state_after) to 99%.
- False alarms on unmutated copies are 0, but only by construction, because a copy is identical to its class.
- In the real setting, where a new unit has no claimed class:
  - Name-neighbour contradiction flags 6.7% of units with precision 9.4%, close to the 7.5% base rate.
  - Contradiction or lint has a clean false-alarm rate of 8.3%. That gives precision 46% at 7.5% fault arrival and 17% at 2%.
  - False twins (449 units, about 40% of the bad ones) are found by only 4-15% by any cheap rule. The top 1% of belief contains none of them.
  - Units in big same-fingerprint groups are bad more often (16-18% against 5%), so twin support does not make a unit more trustworthy.

**Belief-aware SYS2 gate.**
- Belief of the committed piece was added as a gate feature. The 2,447 old pieces have no belief.
- The control reproduces SYS2: T1 success 29.4%, wrong 4.4%.
- At wrong <= 5%, T1 success is +1.8 [-0.4,+4.0], and wrong commits rise by +2.2 [+0.6,+4.1].
- T2 is +0.3 [-1.0,+1.5]. T3 is +1.7 [+0.6,+2.8], but shuffled belief gives the same +1.7.
- At wrong <= 10%, nothing is proven.
- This is a FAIL.

**Recovery after a corrupted source.**
- Real bad-heavy packages (21 of them): within-package AUC does not change as failures are revealed.
- Planted fully-corrupted clean packages (130 usable): after k verified failures, the share of the remaining corrupted units that reach the lowest-5% group is 0.2% at k=1, 6.8% at k=3 and 21.6% at k=5. Precision is 100%.
- Half-corrupted packages: 1.4%, 5.4% and 16%.
- Controls are clean: 0 false alarms after 3 passes on a clean package, and shuffled provenance gives 1.1%.
- The direction is right, but the speed is far too slow. The pass line needed 60% at k=3.
- Forcing a "fragile source" prior (a proposal, not label-free) was no better.

**Pass lines.**

| line | verdict | note |
|---|---|---|
| P1 AUC >= 0.80 | FAIL | U 0.70, S10 0.796; it does not beat the supervised-probe baseline by 0.05 |
| P2 precision in lowest 5% | PASS | 58% vs 22.5% needed |
| P3 calibration | PASS | |
| P4 lowest 10% finds >= 35% (>= 20% on later-found) | PASS | |
| P5 shuffled-provenance AUC <= 0.55 | FAIL as written | The line was badly made: unit evidence carries the signal. The shuffled-evidence control and the vanishing source gain are clean. |
| P6 source layer adds >= +0.02 AUC | PASS on all units only | |
| P7 contradiction detector | FAIL in the real setting | |
| P8 belief-aware gate | FAIL | |
| P9 recovery | FAIL | |

**Limits.**
- One seed.
- Labels come from PROVE2 itself, whose residual error is 0.44%.
- Lint overlaps with how PROVE1 found clock/random units, so U partly rediscovers that.
- The choice to anchor on lint was made after the first EM failure.
- Planted recovery was injected at the label level. The cheap evidence for those units was unchanged.
- Licence and br1 test evidence are not stored per unit, so they were not used.
- There are no Python units, and no real-mutant node run on the stored probes beyond the existing PROVE1 results.

**Files.** In C:\Users\ilver\Desktop\AI\fork_az\guided\bio2\: bel.py, feats.py, run_main2.py, run_gate.py, run_recover.py, run_contra.py and run_contra2.py (code), plus res_main2.json, res_main.json, res_recover.json, res_contra_planted.json and run_gate.log (results).
