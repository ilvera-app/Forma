# GC6: normal-input filter + donor-vector rule pick (real bugs)

Saved by main (subagent could not write REPORT.md). Numbers verified from out/summary.txt.
Pass line: vf finds >= 6/16 with alarms <= 20/159 AND v beats shuffled by > 2 SE. RESULT: FAIL both.

| arm | finds /16 (strict) | alarms /159 |
|---|---|---|
| a all rules | 9 (8) | 133 |
| f all rules + filter (hand rule) | 5 | 72 |
| f2 stricter filter | 5 | 62 |
| v vector pick | 0 | 5 |
| vf vector pick + filter | 0 | 2 |
| vS shuffled, mean of 50 | 0.08 | 4.1 |

v - vS on finds-minus-alarms: -0.94 +- 1.53 (no learning signal).
Why filter leaks: recorded self-calls carry junk from outer callers. Why it loses finds: 4 real-bug functions have no normal-use calls.
Why vector pick fails: in T4 train the rules that catch real bugs (own_keys, roundtrip, distinct) never apply; only type_stable is picked.
Lesson: planted-bug training data (T4) does not hold the kinds of real bugs. Neighbours there cannot teach which rules fit.
