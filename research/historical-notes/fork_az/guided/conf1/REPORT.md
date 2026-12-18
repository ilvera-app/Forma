# CONF1 report: cheap conflict test for false twins (2026-12-09). Plain words.
One seed. Pass lines written first: PASS_LINES.md. Code: pool.py (run), strat.py, run.py, run2.py, run3.py, structf.py. Logs: work/run.log, work/run2.log.

## Short verdict
The main pass line FAILS. With 10 inputs per class the best honest test finds 57% of false-twin classes (name-family split) and 32% (strict package split), at about 1% false alarms. Needed: 70% on both. Random inputs find only 8.5%. So choosing inputs well helps a lot (+24 to +49 points over random, intervals above 0), but it is not enough at 10 inputs. At 20 inputs: 69% (name split) / 48% (package split).

## Data
6,110 units in 1,351 same-fingerprint classes (207 classes, 449 units have the false_twin label). All run on a NEW pool of 2,345 inputs (new seeds, not PROVE2's), fixed clock and random, node --permission, as PROVE2. 8 units crashed or were slow and are left out. Strategies were simulated on the output table, cost = inputs per class.
Ceiling (all 2,345 inputs): 98.6% of false-twin classes split; 2.9% of other classes also split (maybe real undiscovered splits; 95% of false-twin units differ from their class majority). So the table is good enough.

## Results (class level, recall of 207 false-twin classes / false alarm on 1,139 others)
Split A = strict leave-package-out (training uses only classes sharing no package with the test fold; only ~25% of classes left to train). Split B = leave-function-name-out.
| strategy | k=3 | k=5 | k=10 | k=20 | k=40 |
| RANDOM (mean of 50) | 2.7% | 4.3% | 8.3% | 15.1% | 25.2% |
| hand battery (categories) | 6.8% | 11.6% | 21.3% | 24.6% | 36.2% |
| ACTIVE (rules from source features, label-free) | 3.4% | 4.8% | 8.2% | 11.6% | 19.3% |
| LEARNED per-class picker A / B | 18 / 23% | 22 / 32% | 28 / 45% | 31 / 58% | 42 / 71% |
| learned global battery A / B (split rate) | 26 / 38% | 30 / 39% | 34 / 43% | 43 / 47% | 52 / 57% |
| COVER battery (greedy cover of training classes) A / B | 23 / 30% | 29 / 40% | 32 / 58% | 48 / 69% | 56 / 76% |
Random at k=80/160: 38% / 53%. COVER at k=160: 70% (A) / 85% (B). False alarms stay 0.2% to 1.7% in every row (intervals in work/run.log, run2.log).
Paired vs random at k=10 (recall points): COVER A +24 [18,29], COVER B +49 [43,55]; ACTIVE -0.1 [-3.5,+3.2] (ties random: DROPPED); hand battery +13 [9,19].
Sequential stopping: avg inputs actually run is 9.4 of 10 (A: 9.6): barely saves, because most classes never disagree (86% of classes have no false twin) and those need all k inputs.
Member-runs cost is inputs x class size; not reduced.

## Structural features (source differences, nothing run)
Class AUC 0.70 [0.67,0.73] (split A) and 0.77 [0.74,0.80] (B). Best single feature: helper-call differences 0.72, class size 0.68. Shuffled-label control 0.41-0.44. C5 (>=0.75): FAIL on A, pass on B.
Class AUC from disagreement counts on COVER inputs + structure: k=10: 0.79 (A), 0.89 (B); k=40: 0.85 (A), 0.93 (B). C2 (>=0.85): PASS only at k=40 on A (cost 40, not cheap) and k>=10 on B; so at <=10 inputs it fails on A.
Combining COVER k=10 with "top 5% structure score": recall 41% (A) / 62% (B) at ~5.5% false alarm. Still below 70.

## Unit level
COVER k=10: false-twin units flagged 34% (A) / 47% (B), other class members flagged 0.7-1.0%. At k=20: 47% / 63%.

## Examples
Caught (first-split input number): alternateCase1, reverse (24 packages, 7 twins), fromCodePoint, TimeUtils.wasClockTurnedBack.
Missed at k=10 (B): extractUrls, extractURLs, isJWT, url.isAbsolute, isUrl, isEmail, isPort, isCn: validators that differ on a few URL/email/JWT-shaped strings. Missed classes split on a median of 4 of 2,345 inputs (caught: 18). The inputs that split missed classes most: Turkish/German special letters (İ, ẞ, ΑΣ, ς), emoji, mixed Unicode. Some have 0 splits in my pool (the PROVE2 split came from another input set).
So: false twins are rare-input differences; a general battery cannot see classes that need a URL/email/JWT-shaped input. A picker that knew the class "wants URLs" would; my source-rule picker (ACTIVE) did not manage it.

## Integration with BIO2 belief (C6, unit level, all 14,871 units, 5 folds)
| model | AUC | bad found in lowest-belief 10% |
| BIO2 belief only | 0.696 | 43.3% |
| + "is in a class" + class size (fair baseline) | 0.796 | 42.9% |
| + conflict (COVER k=10 disagreement, class flag, structure) | 0.830 | 54.2% |
| conflict shuffled among class units | 0.797 | 43.2% |
Conflict gain vs fair baseline: AUC +0.034 [+0.024,+0.046], lift +11 points [+8,+14]. Passes C6 on all units. Caution: most of the first jump (0.70 to 0.80) is just "unit sits in a twin class", which BIO2 did not use in this simple model. On units PROVE1 missed (population B) there is no real gain: 0.750 to 0.769, lift 49.0 to 50.0 (belief alone is better there: 0.815, 58%). False-twin units AUC: belief alone 0.43 (worse than a coin), fair baseline 0.74, with conflict 0.81.
C7 (SYS2 gate): NOT run. BIO2's belief already gave no gate gain, and the conflict score only exists for pieces in twin classes. Untested.

## Pass lines
C1 FAIL (k=10: 57% / 32%; best at 10 inputs). C2 FAIL at <=10 inputs on A (0.79), pass B (0.89) and at k=40. C3 PASS for the learned/cover pickers (+24, +49), FAIL (drop) for ACTIVE. C4: best k=10 reaches 33-58% of the 98.6% ceiling. C5 split A fail, B pass. C6 PASS on all units, no gain on B. C7 not run.

## What this means
1. Cheap random inputs do not find false twins (8% at 10). Learned input choice multiplies that by 4-7x but stops at about 57% (names unseen) or 32% (packages unseen, with little training data). More inputs help slowly: 69% at 20, 76% at 40 (B).
2. Two cheap, honest uses: ranking (conflict adds +11 points to bad-found-at-10%) and a 10-input screen that catches half of false twins at ~1% false alarm, so the full check only has to be spent on the rest.
3. For 70% on unseen packages the likely next step (untested): a bigger training set (more classes/packages) and class-kind input sets (URL/email/JWT/Unicode-case), then re-test.

## Limits
One seed; labels are PROVE2's (residual error 0.44%), and PROVE2's false-twin inputs came from the same generators (gen3 / fresh) as my pool, with new seeds, so the pool is in-distribution. Split A trains on only ~25% of classes. "False alarm" counts splits PROVE2 did not label (some may be real). Folds were made once (seed 1). Hand battery and ACTIVE rules were made by me before seeing results but not tuned. The pool run took 8 units out; 1 unit looked stateful (called twice, differs). Per-class costs not reduced by sequential stopping. C7 not run.
