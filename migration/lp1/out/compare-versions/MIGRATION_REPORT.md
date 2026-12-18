# MIGRATION REPORT: compare-versions 6.1.1 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 11.
- Translator form (dynamic Rust, exact copy of JS behaviour): 9 of 11 match the real library on every recorded case.
- Typed form (plain Rust types): 3 of 11 match on every recorded case.
- Proven for all inputs (PROVEN): 1. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 7 of 11 pass. A function that fails any rule is not a pass.
- Not migrated: 0. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 2 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 2, 'failed': 0}.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| validateAndParse | utils | dynamic | TESTED | clean 594/594 | - | - | ok | PASS |
| isWildcard | utils | typed | PROVEN | clean 465/465 | clean 428/428 | PROVEN | ok | PASS |
| tryParse | utils | dynamic | TESTED | clean 521/521 | - | - | ok | PASS |
| forceType | utils | typed | TESTED | unresolved 915/919 | clean 69/69 | SKIPPED | warn | fail G7 |
| compareStrings | utils | dynamic | UNRESOLVED | unresolved 939/941 | - | - | ok | fail G2 |
| compareSegments | utils | dynamic | TESTED | clean 881/881 | - | - | ok | PASS |
| compare | compare | dynamic | TESTED | clean 1109/1109 | - | - | ok | PASS |
| assertValidOperator | compare | dynamic | TESTED | clean 456/456 | - | - | ok | PASS |
| validate | validate | dynamic | TESTED | clean 455/455 | - | - | ok | PASS |
| validateStrict | validate | typed | TESTED | clean 453/453 | clean 302/302 | UNKNOWN | warn | fail G7 |
| satisfies | satisfies | dynamic | TESTED | clean 949/949 | - | - | ok | fail G5 |

## The two scores
- Score 1, translator: 9 of 11.
- Score 2, typed Rust: 3 of 11.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [REAL-INSIDE] `satisfies` (cv.sat_self): input `"2.7.8"`
  - original gives: `Error: Invalid argument not valid semver ('*' received)`
  - why this is unintended: Same root cause as cv.oracle_sat: satisfies(v,"*") throws "Invalid argument not valid semver".
  - proposed fix (NOT applied): Accept "*".
  - decision: waiting for the owner
- [REAL-INSIDE] `satisfies` (cv.oracle_sat): input `["2.1.0","*"]`
  - original gives: `Invalid argument not valid semver ('*' received)`
  - why this is unintended: satisfies("1.1.1","1.x") is false (npm: true). compareSegments pads missing segments with "0", so partial versions behave as x.y.0 and "x" only wildcards its own slot. "*" and "x" alone throw (validateAndParse). README claims npm ranges.
  - proposed fix (NOT applied): Treat missing segments after a wildcard/partial range as wildcards; accept "*" / "x" / "" as any-version.
  - decision: waiting for the owner

## What could not be migrated, and why
- every function has a Rust form.

Functions only in the dynamic (translator) form, why no typed form: 
- `validateAndParse`: shift on a temporary
- `tryParse`: type clash str vs num
- `compareStrings`: destructuring declaration parr
- `compareSegments`: destructuring declaration parr
- `compare`: call of unknown function compareVersions
- `assertValidOperator`: rustc rejected: error[E0277]: can't compare `&f64` with `f64`
- `validate`: module value semver not a printable constant
- `satisfies`: expression fn

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `compare_versions_rs` in `e2e/out/compare-versions/crate/`:
- `src/utils/` from the original file `lib/esm/utils.js`: validateAndParse, isWildcard, tryParse, forceType, compareStrings, compareSegments
- `src/compare/` from the original file `lib/esm/compare.js`: compare, assertValidOperator
- `src/validate/` from the original file `lib/esm/validate.js`: validate, validateStrict
- `src/satisfies/` from the original file `lib/esm/satisfies.js`: satisfies
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 2 passed, 0 failed.

## Build and test
```
cd e2e/out/compare-versions/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh compare-versions`

## How the model decided (training log)
- Decisions logged for this library: 101 (state, scores, decision, outcome) in `e2e/out/compare-versions/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
