time: 2026-12-09T00:24:39.706Z
source: agent-a7ecfc10eb7e9e400.jsonl
(helper output, saved verbatim; not owner text)

CONF1 done. Main pass line FAILED. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\conf1\REPORT.md (pass lines: PASS_LINES.md; MASTER.md milestone appended; nothing else changed).

Setup: 6,110 units in 1,351 same-fingerprint classes (207 classes / 449 units labelled false_twin) run on a new 2,345-input pool under node --permission. Full pool splits 98.6% of false-twin classes (2.9% of other classes also split). Splits: A = strict leave-package-out, B = leave-function-name-out.

Class recall (false alarms 0.2-1.7%):
- k=10: random 8%; hand battery 21%; ACTIVE source-rule picker 8% (ties random, dropped); learned picker 28% (A) / 45% (B); greedy-cover battery 32% (A) / 58% (B).
- k=20: cover 48% / 69%. k=40: 56% / 76%. Random needs 160 inputs for 53%.
- C1 (>=70% at <=10 inputs on both splits): FAIL. Cover beats random at k=10 by +24 (A) and +49 (B), intervals above 0.
- Sequential stopping saves almost nothing (9.4 of 10 inputs).
- Structure-only class AUC 0.70 (A) / 0.77 (B); with disagreements at k=10: 0.79 / 0.89 (C2 fails on A at <=10 inputs).
- C6 integration with BIO2 belief: AUC 0.796 (fair baseline) to 0.830 with conflict, lift +11 points, shuffled control clean; no real gain on units PROVE1 missed. C7 (SYS2 gate) not run.
- Missed false twins are validators (isUrl, isEmail, isJWT) that differ on rare URL/email-shaped inputs.

Limits: one seed; labels from same generators with new seeds; 8 units excluded. Files in C:\Users\ilver\Desktop\AI\fork_az\guided\conf1\.
