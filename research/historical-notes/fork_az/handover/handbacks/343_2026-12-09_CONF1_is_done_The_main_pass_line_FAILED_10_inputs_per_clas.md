time: 2026-12-09T00:21:33.370Z
source: agent-a7ecfc10eb7e9e400.jsonl
(helper output, saved verbatim; not owner text)

CONF1 is done. The main pass line FAILED: 10 inputs per class do not find 70% of false twins. The full report is in C:\Users\ilver\Desktop\AI\fork_az\guided\conf1\REPORT.md, and I appended a milestone to fork_az/MASTER.md. I changed nothing outside conf1/.

**Setup.** All 6,110 units in same-fingerprint classes (1,351 classes) were run on a new pool of 2,345 inputs with new seeds. They ran under node --permission with 2 processes at BelowNormal priority. 207 of the classes (449 units) carry the false_twin label.
- Running all 2,345 inputs splits 98.6% of the false-twin classes. It also splits 2.9% of the other classes, which may be real splits PROVE2 did not label. So the table is good enough to judge strategies.
- Every strategy was simulated on that output table. Cost is inputs per class.
- Pass lines are in conf1/PASS_LINES.md, written before any number.
- Two held-out splits were used:
  - Split A is strict leave-package-out. Training leaves only about 25% of classes.
  - Split B is leave-function-name-out.

**Class recall of false-twin classes (false alarms 0.2–1.7% in every row):**

| Strategy | k=10 | k=20 | k=40 |
|---|---|---|---|
| Random inputs | 8% | 15% | 25% |
| Hand-made battery | 21% | 25% | 36% |
| ACTIVE (rules from source features) | 8% | 12% | 19% |
| Learned per-class picker, A / B | 28 / 45% | 31 / 58% | 42 / 71% |
| Greedy cover battery, A / B | 32 / 58% | 48 / 69% | 56 / 76% |

- **Main line (C1) FAIL.** The best 10-input result is 58% on split B and 32% on split A, against 70% needed on both. At 20 inputs it is 69% (B) and 48% (A). Random inputs reach only 53% at 160 inputs.
- **Choosing inputs helps.** The cover battery beats random at k=10 by +24 points on A and +49 on B, with intervals above 0. The hand battery gains +13.
- **ACTIVE ties random** (−0.1 points, interval [−3.5, +3.2]), so it is dropped.
- **Sequential stopping barely saves anything.** The average is 9.4 inputs run out of 10, because most classes never disagree.
- **Structure only (source differences, nothing run), C5/C2.**
  - Class AUC is 0.70 on A and 0.77 on B. The best single feature is helper-call differences at 0.72. The shuffled-label control gave 0.41–0.44.
  - Disagreements plus structure reach class AUC 0.79 (A) and 0.89 (B) at k=10, and 0.85 / 0.93 at k=40.
  - Cover k=10 plus the top 5% by structure score gives 41% (A) / 62% (B) recall at about 5.5% false alarm.
- **Examples.**
  - Caught: alternateCase1, reverse (24 packages), fromCodePoint, TimeUtils.wasClockTurnedBack.
  - Missed: extractUrls, isJWT, isUrl, isEmail, isPort. These are validators that differ on a few URL, email or JWT-shaped strings.
  - Missed classes split on a median of 4 of 2,345 inputs, against 18 for caught ones. The most-splitting inputs for missed classes were special Unicode letters (İ, ẞ, ς) and emoji.
- **Integration with BIO2 belief (C6), all 14,871 units, 5 folds.**
  - Belief alone: AUC 0.696, lift 43% (bad found in the lowest-belief 10%).
  - Adding "unit sits in a twin class" plus class size, as a fair baseline: AUC 0.796, lift 43%.
  - Adding conflict on top: AUC 0.830, lift 54%. The gain over the fair baseline is +0.034 AUC [0.024, 0.046] and +11 lift points [8, 14].
  - Shuffling the conflict score gives 0.797 and 43%, so the control is clean.
  - Most of the first jump (0.70 to 0.80) is just "unit sits in a twin class", which BIO2's simple model did not use.
  - On units PROVE1 missed, the conflict gain is small (AUC 0.750 to 0.769, lift 49% to 50%). Belief alone is better there (0.815, 58%).
  - On false-twin units, AUC goes 0.43 (belief alone) to 0.81.
- **C7 (SYS2 gate) was not run.** BIO2's belief already gave no gate gain, and the conflict score only exists for units in twin classes. It is untested.

**Limits.** One seed, and the folds were made once. PROVE2's labels came from the same input generators as my pool, so the pool is in-distribution. Split A trains on very little data. 8 units crashed or were too slow and were left out. One unit looked stateful.

**Untested proposal.** A larger training set (more classes and packages) plus input sets chosen by class kind (URL, email, JWT, Unicode case) might reach 70% on unseen packages.

Files are in C:\Users\ilver\Desktop\AI\fork_az\guided\conf1\:
- REPORT.md
- PASS_LINES.md
- pool.py
- strat.py
- run.py
- run2.py
- run3.py
- structf.py
- work/run.log
- work/run2.log
- work/res_*.jsonl (raw pool outputs)
