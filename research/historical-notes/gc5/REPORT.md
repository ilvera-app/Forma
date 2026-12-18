# GC5: guess intent rules, check by running (real bugs)

Saved by main (subagent could not write REPORT.md). Numbers verified from out/summary.txt; two finds spot-checked in out/look_claims.txt.

Pass line (main): arm c (Qwen picks rules) finds >= 4/16 with false alarms <= 10/159.
RESULT: FAIL. c = 3/16 finds, 13/159 alarms (strict: 2/16).

| arm | finds /16 | alarms /159 | mean node calls |
|---|---|---|---|
| a all rules | 9 (strict 8) | 133 | 85 |
| b keyword pick | 8 (strict 7) | 57 | 22 |
| c Qwen 0.5B pick | 3 (strict 2) | 13 | 8 |

tau 3.54 fit on bm1 T4 train only. Budget 200 node calls/function, never used up.
Paired finds-minus-alarms: c-a +114 +-7.2, c-b +39 +-7.0, b-a +75 +-6.7 (c wins only by staying quiet).
All 280 clean-code claims hand-checked: 150 junk-input behaviour, 130 rule-does-not-fit noise. None a real bug in normal use.
Real finds: querystringify empty key, ngeohash neighbors at "zzzzz", ngeohash encode junk input, tinyduration accepts bad strings, jsonpointer /constructor, ngeohash neighbor returns self, leb128 short bytes give 0, percentile([]) (lucky).
Missed by all: compare-versions satisfies, fast-diff, jsesc, shell-quote parse, querystringify parse.
Model signal: Qwen 0.5B score barely differs between fitting and non-fitting rules on T4 train.
Caveat: rule list written after reading in1/gc4 summaries (bug kinds known, not per-function facts).

Lesson: checking rules by running finds real bugs (9/16 vs 0/16 for twins). The open problem is choosing which rules a function should obey; the frozen 0.5B donor cannot do it.
