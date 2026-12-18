# CONF2 report: input sets chosen by class kind (2026-12-09). Plain words.
One seed, one run. Pass lines written first: PASS_LINES.md. Code: banks.py, runner4.js, pool2.py, kinds.py, evlib.py, ev.py, evb.py, ev2.py, diag.py. Logs: work2/ev.log, evb.log, ev2.log.

## Short verdict
FAIL. The main pass line (70% of false-twin classes found with 10 inputs on unseen packages, false alarms <= 5%) is NOT met: kind-chosen inputs find 42.5% (A: unseen packages) and 68% (B: unseen function names) at 10 inputs, false alarms 0.7% / 1.1%. The unit-level line (lift >= 60% and AUC >= 0.85 on units PROVE1 missed) is NOT met: AUC 0.775, lift 50.5%. SYS2 gate test: not run (it only runs if recall passes).
What is true: choosing by kind does help, and beats every control (below): +10 points over kind-blind cover at k=10 on A, +8 on B. It is not enough.

## What was run
- Kind classifier (label-free): rule version R (function-name words + source patterns + probe-output types) and a small learned version L (logistic, source tokens + probe-output types, trained on R as weak labels, grouped by package). 8 kinds: url, email, token (jwt/base64/hex/hash), num, uni (case/unicode), date, coll (array/object), text (html/regex/path/version/json). Check by eye of 60 random classes: 48 sensible, 4 wrong, 8 got no kind. L agrees with R weakly (F1 0.17 email to 0.72 uni): 1,351 classes, 207 got no kind from R.
- New banks: 1,339 new inputs (url 168, email 146, token 145, num 171, uni 213, date 131, coll 104, text 295): valid/near-miss/edge of each format; 238 are typed values (numbers, NaN, -0, sparse arrays, nested objects, Date objects) built inside the runner. All 6,110 units run on them (node --permission, same limits, 2 processes BelowNormal): 6,098 ok; 3 slow, 9 timed out, 3 crashed (left out). Old outputs on 2,345 inputs reused, not rerun.
- Selection: greedy cover on training classes, training classes that share the kind count 1, others 0.25 (fixed before results; 0 and 1 also shown). Same folds and strict training as CONF1.

## Important finding about the typed inputs (control)
The 238 typed inputs split 43% of NON-false-twin classes (string-only new inputs: 5.6%; old pool: 2.9%). Pieces with equal fingerprints still behave differently on non-string input; PROVE2 never labelled that. With typed inputs allowed, recall looks like 79% at 10 inputs, but false alarms are 37%, so that run FAILS the 5% line (work2/ev.log). I dropped typed inputs from the main test (string inputs only, as the labels were made) and say so here. These typed differences may be real but unlabeled; not tested.
Ceiling (all candidates, class level): old pool 98.6% recall / 2.9% false alarm; old + new strings 99.0% / 6.1%; new strings only 90.8% / 5.6%.

## Results: class recall of 207 false-twin classes, false alarm in brackets (1,139 other classes), string inputs only
| strategy | A k=5 | A k=10 | A k=20 | B k=5 | B k=10 | B k=20 |
| random old pool | 4% | 9% | 15% | same | same | same |
| random inside own kind bank | 22% | 31% (0.8) | 41% | same | same | same |
| cover, kind-blind, old pool (CONF1 method) | 29% | 32% (0.5) | 45% | 40% | 58% (0.8) | 69% |
| cover, kind-blind, old + new strings | 28% | 33% (0.7) | 46% | 46% | 60% (1.1) | 72% |
| KIND cover, rule kinds (alpha 0.25) | 35% | 42.5% (0.7) | 48% (1.0) | 59% | 68% (1.1) | 75% (1.8) |
| KIND cover, learned kinds | 35% | 42.5% (0.5) | 48% | 57% | 68% (1.0) | 72% |
| SHUFFLED kinds (control) | 26% | 37% (0.7) | 47% | 42% | 54% (1.2) | 70% |
Intervals (class bootstrap, 95%): KIND rule A k=10 [36,49]; B k=10 [61,75]. False alarms stay under 2% everywhere.
Paired recall differences at k=10, KIND(rule) minus: random in own kind bank A +11.8 [5,19], B +37; blind cover (new strings) A +9.7 [4.3,14.0], B +8.2 [3.9,12.6]; shuffled kinds A +5.8 [1.0,10.6], B +14.0 [7.5,19.3]; CONF1 cover (old pool) A +10.1 [4.8,15.0], B +10.6 [5.8,15.7]. Pure kind (alpha 0) is about the same on A (43%), a bit worse on B.
Drop rule (kind banks tie random banks): NOT triggered, kind choice beats the controls. A train-only false-alarm filter on inputs changed nothing for string inputs (it fixes the typed ones: 42.5% at 0.8% false alarm with typed inputs allowed, same as strings only).

## Why it fails (examples at A, k=10, rule kinds)
Caught (88 of 207): alternateCase1, reverse, fromCodePoint, md5, isInteger, checkFibonacci, mask, titleCase, capitalize, escapeHtml, normalize, toAscii, trim, dedent.
Missed (119): extractUrls, extractURLs, isJWT, url.isAbsolute, isUrl, isEmail, isCn, isPort, isNumeric, isPalindrome, isInt, isDigit, stripHtml, unescape, escape, stripAnsi, lines, readingTime.
The new URL bank does split isUrl/extractUrls/isEmail (on 51, 36, 57 of the new strings, e.g. 'http:///', 'http://.com', 'a@b.c'). But no 10 of them can be chosen from other packages: there are only 11 URL, 4 email, 31 token false-twin classes, and in the strict split the training side sees a third of them. Class kinds with few examples cannot teach which input splits. Even the whole own-kind bank splits only 64% (url), 25% (email), 74% (token), 44% (num) of its false-twin classes: kind banks are not sharp enough. Missed classes split on a median of 13 of the string inputs, caught ones on 44.
False alarm classes (A, k=10, 8): isIndex, singular, uncapitalize, chunk, count, round, format, one unnamed.

## Unit level (all 14,871 units, 5 folds grouped by package)
| model | AUC all | lift (bad found in lowest 10%) all | AUC units PROVE1 missed | lift PROVE1 missed |
| belief (BIO2) only | 0.696 | 43.3% | 0.815 | 58.2% |
| + in a class + class size (fair base) | 0.796 | 42.9% | 0.750 | 49.0% |
| + conflict, CONF1 cover k=10 | 0.830 | 54.4% | 0.769 | 50.0% |
| + conflict, KIND cover k=10 | 0.842 | 58.3% | 0.775 | 50.5% |
| same, k=20 | 0.844 | 60.2% | 0.779 | 52.6% |
| KIND conflict shuffled among class units | 0.795 | 42.9% | 0.750 | 49.0% |
KIND vs fair base (all units): AUC +0.035..+0.061, lift +12..+19 points (interval above 0). Over CONF1 cover: AUC +0.006..+0.020, lift +2..+6. On units PROVE1 missed: AUC +0.012..+0.036, lift -0.5..+4.3 points over the fair base; belief alone is still better there (0.815 / 58%). Flagged false-twin units at k=10: 42.5% (CONF1 cover 33.9%), other class members 0.8%. D2 FAIL.

## Pass lines
D1 FAIL (A 42.5%, B 68%; needs 70% on A). D2 FAIL (AUC 0.775, lift 50.5%). D3 PASS (kind beats random bank +12, blind cover +10, shuffled kinds +6 on A). D4 reported (ceilings above). D5 not run (D1 failed).

## What this means
1. Class kind helps (+10 points), but 10 inputs at 70% on unseen packages is out of reach with the data we have: validators (URL, email, JWT, port) are too few to learn from, and the kind banks cover them only partly.
2. Real gain is the new string banks used together with kind choice: A 32% to 42.5%, B 58% to 68% at 10 inputs, false alarms about 1%. At 20 inputs B reaches 75%.
3. A new, unlabeled finding: typed (non-string) inputs split 43% of "good" classes. Whether those are real hidden bugs is not tested; it would need a label.
4. Next step (untested proposal): more false-twin examples of the rare kinds (URL, email, token) would be the best lever; or accept 20 inputs for a 75% screen on unseen names.

## Limits
Banks were written after I read CONF1's list of missed classes (isUrl, isEmail, isJWT, isPort, extractUrls), so the banks are tuned to those families; the folds only test the selection, not the banks. Kind rules were made before results and not tuned; the L model learns from the R rules. One seed, folds made once. Intervals over classes, not over packages (class AUC intervals for the unit table are over packages). False alarms count splits PROVE2 did not label. 12 units out (slow, crash). Typed inputs excluded from the main table after seeing their false-alarm rate (reported above).
