# MIGRATION REPORT: fast-diff 1.3.0 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 19.
- Translator form (dynamic Rust, exact copy of JS behaviour): 17 of 19 match the real library on every recorded case.
- Typed form (plain Rust types): 6 of 19 match on every recorded case.
- Proven for all inputs (PROVEN): 2. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 7 of 19 pass. A function that fails any rule is not a pass.
- Not migrated: 0. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 4 real, 0 design choices, 1 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 6, 'failed': 0}.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| diff_main | diff | dynamic | TESTED | clean 1373/1373 | - | - | ok | PASS |
| diff_compute_ | diff | dynamic | TESTED | clean 886/886 | - | - | ok | PASS |
| diff_bisect_ | diff | dynamic | TESTED | clean 884/884 | - | - | ok | fail G5 |
| diff_bisectSplit_ | diff | dynamic | TESTED | clean 1162/1162 | - | - | ok | PASS |
| diff_commonPrefix | diff | typed | TESTED | skipped 0/0 | clean 378/378 | SKIPPED | warn | fail G7 |
| diff_commonOverlap_ | diff | dynamic | TESTED | clean 883/883 | - | - | ok | PASS |
| diff_commonSuffix | diff | typed | TESTED | skipped 0/0 | clean 407/407 | SKIPPED | warn | fail G7 |
| diff_halfMatch_ | diff | dynamic | TESTED | clean 887/887 | - | - | warn | fail G5,G7 |
| diff_cleanupSemantic | diff | dynamic | TESTED | clean 544/544 | - | - | ok | fail G5 |
| diff_cleanupSemanticLossless | diff | dynamic | TESTED | clean 549/549 | - | - | ok | fail G5 |
| diff_cleanupMerge | diff | dynamic | TESTED | clean 895/895 | - | - | warn | fail G5,G7 |
| is_surrogate_pair_start | diff | typed | PROVEN | clean 417/417 | clean 386/386 | PROVEN | warn | fail G7 |
| is_surrogate_pair_end | diff | typed | PROVEN | clean 416/416 | clean 382/382 | PROVEN | warn | fail G7 |
| starts_with_pair_end | diff | typed | TESTED | clean 452/452 | clean 421/421 | SKIPPED | warn | fail G7 |
| ends_with_pair_start | diff | typed | TESTED | clean 538/538 | clean 384/384 | SKIPPED | warn | fail G7 |
| remove_empty_tuples | diff | dynamic | TESTED | clean 551/551 | - | - | ok | PASS |
| make_edit_splice | diff | dynamic | TESTED | clean 1283/1283 | - | - | ok | PASS |
| find_cursor_edit_diff | diff | dynamic | TESTED | clean 971/971 | - | - | ok | fail G5 |
| diff | diff | dynamic | TESTED | clean 1269/1269 | - | - | ok | PASS |

## The two scores
- Score 1, translator: 17 of 19.
- Score 2, typed Rust: 6 of 19.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [REAL-OUTSIDE] `diff` (fd.reconstruct): input `["b😀 😀c\ude00b\ud83d","\nca\n\n\ud83db \ud83d"]`
  - original gives: `RangeError: Maximum call stack size exceeded`
  - why this is unintended: Same stack overflow, hit via lone-surrogate inputs.
  - proposed fix (NOT applied): none proposed
  - decision: waiting for the owner
- [REAL-OUTSIDE] `diff` (fd.normalform): input `["😀\nb\ude00\ud83dé\ud83da","\ud83d \ude00\n\nc"]`
  - original gives: `RangeError: Maximum call stack size exceeded`
  - why this is unintended: Same stack overflow, hit via lone-surrogate inputs.
  - proposed fix (NOT applied): none proposed
  - decision: waiting for the owner
- [REAL-OUTSIDE] `diff` (fd.cursor): input `["\ud83dé\ude00\nc\ude00\n😀","😀😀  ",6]`
  - original gives: `Maximum call stack size exceeded`
  - why this is unintended: Same stack overflow with cursor_pos and lone surrogates.
  - proposed fix (NOT applied): none proposed
  - decision: waiting for the owner
- [FALSE-ALARM] `diff` (fd.prefix): input `["ab","acbcab"]`
  - original gives: `[[1,"acbc"],[0,"ab"]]`
  - why this is unintended: diff("ab","acbcab") = [[1,"acbc"],[0,"ab"]] is a valid diff; common prefix need not be kept. My fact was wrong.
  - proposed fix (NOT applied): none proposed
  - decision: waiting for the owner
- [REAL-OUTSIDE] `diff` (fd.lone_nocrash): input `["\ude00😀\ud83d\ud83dé\ud83d","😀\ud83d"]`
  - original gives: `Maximum call stack size exceeded`
  - why this is unintended: diff("😀","\ud83d \ude00") (second string has lone surrogates) -> RangeError: Maximum call stack size exceeded. Infinite recursion on small input. Well-formed inputs never crashed (fd.wf_nocrash 12000 trials).
  - proposed fix (NOT applied): Guard the surrogate-pair helpers against lone surrogates.
  - decision: waiting for the owner

## What could not be migrated, and why
- every function has a Rust form.

Functions only in the dynamic (translator) form, why no typed form: 
- `diff_main`: recursive type
- `diff_compute_`: .length of num
- `diff_bisect_`: expression new
- `diff_bisectSplit_`: recursive type
- `diff_commonOverlap_`: rustc rejected: error: denote infinite loops with `loop { ... }`
- `diff_halfMatch_`: nested function (closure)
- `diff_cleanupSemantic`: index of Option<?>
- `diff_cleanupSemanticLossless`: nested function (closure)
- `diff_cleanupMerge`: type clash num vs str
- `remove_empty_tuples`: index of Option<?>
- `make_edit_splice`: .length on an undetermined type
- `find_cursor_edit_diff`: recursive type
- `diff`: recursive type

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `fast_diff_rs` in `e2e/out/fast-diff/crate/`:
- `src/diff/` from the original file `diff.js`: diff_main, diff_compute_, diff_bisect_, diff_bisectSplit_, diff_commonPrefix, diff_commonOverlap_, diff_commonSuffix, diff_halfMatch_, diff_cleanupSemantic, diff_cleanupSemanticLossless, diff_cleanupMerge, is_surrogate_pair_start, is_surrogate_pair_end, starts_with_pair_end, ends_with_pair_start, remove_empty_tuples, make_edit_splice, find_cursor_edit_diff, diff
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 6 passed, 0 failed.

## Build and test
```
cd e2e/out/fast-diff/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh fast-diff`

## How the model decided (training log)
- Decisions logged for this library: 174 (state, scores, decision, outcome) in `e2e/out/fast-diff/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
