# GC1 step 1: why the current translator fails on bm1 T1 (train + dev)

Translator = lw1 lifter + lw1 typed printer (gc1/ts/baseline.mjs, a copy of bm1/gen/lw1_baseline.mjs). Graded by the bm1 grader (copy in gc1/lib).
Re-run matches bm1: dev 19/49 (0.388), test 29/114 printed.

## Counts
| cause | train (163) | dev (49) |
|---|---|---|
| right | 49 | 19 |
| lift fails | 0 | 0 |
| unsupported construct (printer refuses) | 114 | 30 |
| does not compile | 0 | 0 |
| compiles but wrong rows | 0 | 0 |
| timeout | 0 | 0 |

Plain finding: every printed answer was right. ALL failures are "the printer refuses a construct". So "guess and check" first had to make candidates exist at all.

## Unsupported constructs (first refusal per function)
train: member read `x[i]` 28, regex 18, type not determined 5, typeof 4, toString 4, repeat 4, indexOf(from) 3, split 3, default/rest params 3, type clash num/str 3, array literal 3, isNaN 3, others 1-2 each (toLowerCase, toUpperCase, trim, parseInt, ++ as value, null, closures, for-of, switch, Math.pow/atan2, `**`, ...).
dev: split 5, toLowerCase 4, undefined 3, type clash num/str 3, null 3, Math.pow 2, isFinite, new, toUpperCase, typeof, MAX_VALUE, regex, `.value`, Array, Number(), for-of (1 each).

## 3 real examples per cause
- member read: turf `dot(u, v) { return u[0] * v[0] + u[1] * v[1]; }`; js-yaml `dropEndingNewline(s) { return s[s.length-1] === '\n' ? ... }`; radashi `titleCase(str) { return str[0].toUpperCase() + str.slice(1) }`.
- regex: `escapeHtml(s)` (5x `.replace(/&/g, ..)`), `addCommas(n)` (`/(\d+)(\d{3})/` in a while loop), `pascal(str)` (replace with a callback).
- string methods: fp-ts `toLowerCase(s)`, `trim(s)`, `padStart(string, max)` (`' '.repeat(..)`).
- (lift fails / compile / wrong rows / timeout: 0 cases, no examples exist.)

## After GC1's new candidate printer (gc1/ts/gprint.mjs), what is left
train: 25 of 163 still have no candidate (function used as a value 2, null 2, num/bool clash 2, `new` 2, member write 2, try, encodeURIComponent, Set/Map/objects ...). All 138 printable train items have a right candidate; 133 with the default choice, 5 need another choice.
dev: 8 of 49 have no candidate (missing argument, member compound assign, regex exec, forEach, `.value`, Array, null, sort).
New cause seen on dev: does not compile (borrow error on `a[i] = f(a)`), fixed (see REPORT, dev-informed).
