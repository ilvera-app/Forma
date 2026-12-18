# GC1: guess and check on bm1 T1 (2026-11-28)

## Built
- FAILURES.md: old translator never printed a wrong answer; 100% of failures = printer refuses a construct.
- New candidate printer gc1/ts/gprint.mjs (+ Rust runtime rt2.mjs, regex engine rt_re.mjs; lw1 code copied, not edited): signature-seeded types, lists, x[i], for-of, switch, ++ as value, typeof, null checks, string methods, JS number->string, toString(radix), toFixed, parseInt/parseFloat/Number, map/filter/some/every/reduce, regex test/replace(+callback)/split/search.
- Moves (choice points): out-of-range read (empty/panic/undefined-text/Option-compare), case map (Unicode/ASCII), pow (powf/powi), libm, undecided type, receiver kind, empty array type, uninit var, reverse in place, fall-off-end, regex /i fold, callback missing group.
- Checker during search: rustc + 3 prompt examples + 80 own rows from running the prompt's JS on own inputs. Never private rows.
- Arms at budget K: b fixed order, b random (20 seeds), c learned ranker (logistic, trained on train outcomes: move x last failure kind).

## Results (bm1 grader)
| arm | dev n=49 | test n=114 | test claimed | test wrong-claimed |
|---|---|---|---|---|
| a old translator | 0.388 +- 0.070 | 0.254 +- 0.041 | 29 | 0 |
| b fixed K=2 (TRANSLATOR) | 0.816 +- 0.055 | 0.667 +- 0.044 | 80 | 4* |
| b random K=2 | 0.820 +- 0.055 | 0.667 +- 0.044 | 80 | 4* |
| c ranker K=2 (WITH-AI) | 0.837 +- 0.053 | 0.667 +- 0.044 | 80 | 4* |
| b fixed / c at K=3 | 0.837 / 0.837 | 0.667 / 0.667 | | |

- New translator vs old on test: +0.412, paired SE 0.046.
- c vs b on test (K=2): +0.000, paired SE 0.000 (fixed and random). Dev: +0.020 +- 0.020. The learned ranker did NOT earn its place: few candidates per item (mean 1.1-1.6), default right in 133 of 138 printable train items.
- *All 4 wrong-claimed answers match every grader row (checked after, 38-39 rows, 0 bad). The grader's anti-cheat zeroed them because 3 output strings ("abc", "123", " x ") appear inside our runtime text (e.g. digit table). Official test score stays 0.667; rows-only would be 0.702 (not official). Actually wrong behaviour claimed: 0.

## Pass lines
- L1 reproduce bm1 arm a: PASS. L2 translator > bm1 best by > 2 SE: PASS.
- L3 ranker beats b by > 2 SE: FAIL.
- L4 wrong-claimed <= 3%: FAIL as written (3.5%), cause = anti-cheat on runtime text.
- L5 K=2 frozen on dev, test run once: PASS. Dev-informed changes (2): borrow fix for `a[i] = f(a)`, list twin of the undefined-text move. Dev is slightly optimistic; test clean.
- L6 looked at 5 right (asciiTrim, validateTime, decodeEscapes, isLetter, _escapeKey) and wrong ones (2 compile errors, 3 all-rows-wrong, all unclaimed; 28 unprintable): PASS. L7, L8: PASS.

## Limits
- 0.25 -> 0.67 is hand-written translator work, not AI. The search adds almost nothing.
- TESTED level only. Not printed yet: try/catch, match(), objects/Map/Set, member writes, encodeURIComponent, sort, functions as values.
