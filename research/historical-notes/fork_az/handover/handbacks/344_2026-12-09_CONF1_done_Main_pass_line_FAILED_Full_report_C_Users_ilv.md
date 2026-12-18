time: 2026-12-09T00:24:02.624Z
source: agent-a7ecfc10eb7e9e400.jsonl
(helper output, saved verbatim; not owner text)

CONF1 done. Main pass line FAILED. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\conf1\REPORT.md (pass lines: PASS_LINES.md; MASTER.md milestone appended; nothing else changed).

Setup: 6,110 units in 1,351 same-fingerprint classes (207 classes / 449 units labelled false_twin) run on a NEW 2,345-input pool under node --permission (2 processes, BelowNormal). Full pool finds 98.6% of false-twin classes (2.9% of other classes also split, maybe real unlabelled). Strategies simulated on the output table. Splits: A = strict leave-package-out (trains on ~25% of classes), B = leave-function-name-out.

Class recall (false alarms 0.2-1.7% everywhere):
- k=10: random 8%; hand battery 21%; ACTIVE source-rule picker 8% (ties random, dropped); learned per-class picker 28% (A) / 45% (B); greedy-cover battery 32% (A) / 58% (B).
- k=20: cover 48% / 69%. k=40: cover 56% / 76%. Random needs 160 inputs for 53%.
- C1 (>=70% at <=10 inputs on both splits): FAIL. Cover beats random at k=10 by +24 [18,29] (A) and +49 [43,55] (B).
- Sequential stopping saves almost nothing (9.4 of 10 inputs run on average).
- Structure-only class AUC 0.70 (A) / 0.77 (B); shuffled-label control 0.41-0.44. Disagreement + structure AUC at k=10: 0.79 (A) / 0.89 (B); at k=40: 0.85 / 0.93. C2 fails at <=10 inputs on A. Cover k=10 + top-5% structure gives 41% (A) / 62% (B) at ~5.5% false alarm.
- Unit level, cover k=10: 34% (A) / 47% (B) of false-twin units flagged, 0.7-1.0% of other class members.
- Missed examples: extractUrls, isJWT, isUrl, isEmail, isPort (URL/email/JWT-shaped inputs); missed classes split on a median of 4 of 2,345 inputs vs 18 for caught. Caught: alternateCase1, reverse, fromCodePoint, TimeUtils.wasClockTurnedBack.
- C6 integration with BIO2 belief (all 14,871 units, 5 folds): belief only AUC 0.696 / lift10 43%; + in-class and class size (fair baseline) 0.796 / 43%; + conflict 0.830 / 54%. Gain over fair baseline +0.034 AUC [0.024,0.046], +11 lift points [8,14]; shuffled conflict 0.797 / 43% (clean). Most of the first jump is just "unit is in a twin class". On units PROVE1 missed there is no real gain (AUC 0.750 to 0.769, lift 49% to 50%). False-twin units AUC: belief 0.43, with conflict 0.81.
- C7 (SYS2 gate) NOT run (BIO2 belief gave no gate gain; conflict exists only for twin-class pieces). Untested.

Limits: one seed, folds made once; PROVE2 labels came from the same generators (new seeds here); 8 units crashed/slow and were left out. Untested proposal: more training classes plus class-kind input sets (URL/email/JWT/Unicode case).

Files in C:\Users\ilver\Desktop\AI\fork_az\guided\conf1\: REPORT.md, PASS_LINES.md, pool.py, strat.py, run.py, run2.py, run3.py, structf.py, work/run.log, work/run2.log, work/res_*.jsonl.
