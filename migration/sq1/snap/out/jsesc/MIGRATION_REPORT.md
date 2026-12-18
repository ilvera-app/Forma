# MIGRATION REPORT: jsesc 3.1.0 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 14.
- Translator form (dynamic Rust, exact copy of JS behaviour): 11 of 14 match the real library on every recorded case.
- Typed form (plain Rust types): 3 of 14 match on every recorded case.
- Proven for all inputs (PROVEN): 3. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 9 of 14 pass. A function that fails any rule is not a pass.
- Not migrated: 0. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 1 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 3, 'failed': 0}.
- Engines used: typed printer from `t4`, translator from `t2`, prover from `pv4`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| forOwn | jsesc | dynamic | TESTED | clean 645/645 | - | - | ok | PASS |
| extend | jsesc | dynamic | UNRESOLVED | unresolved 921/923 | - | - | ok | fail G2 |
| forEach | jsesc | dynamic | TESTED | clean 679/679 | - | - | ok | PASS |
| fourHexEscape | jsesc | typed | PROVEN | clean 509/509 | clean 485/485 | PROVEN | ok | PASS |
| hexadecimal | jsesc | dynamic | UNRESOLVED | unresolved 790/792 | - | - | ok | fail G2 |
| isBuffer | jsesc | dynamic | TESTED | clean 529/529 | - | - | ok | PASS |
| isObject | jsesc | dynamic | TESTED | clean 530/530 | - | - | ok | PASS |
| isString | jsesc | typed | PROVEN | clean 541/541 | clean 354/354 | PROVEN | warn | fail G7 |
| isNumber | jsesc | typed | PROVEN | clean 457/457 | clean 290/290 | PROVEN | warn | fail G7 |
| isBigInt | jsesc | dynamic | TESTED | clean 556/556 | - | - | ok | PASS |
| isFunction | jsesc | dynamic | TESTED | clean 351/351 | - | - | ok | PASS |
| isMap | jsesc | dynamic | TESTED | clean 533/533 | - | - | ok | PASS |
| isSet | jsesc | dynamic | TESTED | clean 533/533 | - | - | ok | PASS |
| jsesc | jsesc | dynamic | UNRESOLVED | unresolved 797/799 | - | - | ok | fail G2,G5 |

## The two scores
- Score 1, translator: 11 of 14.
- Score 2, typed Rust: 3 of 14.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [REAL-INSIDE] `jsesc` (js.opts_combo): input `{"v":289165.4116101563,"o":{"es6":false,"lowercaseHex":true,"escapeEverything":true,"compact":true,"quotes":"double","numbers":"binary"}}`
  - original gives: `{"es6":false,"lowercaseHex":true,"escapeEverything":true,"compact":true,"quotes":"double","numbers":"binary"} 0b1000110100110001101.0110100101011111010010001 -> "__undef__"`
  - why this is unintended: numbers:"hexadecimal"/"binary"/"octal" on a NEGATIVE integer gives 0x-3 / 0b-0.1 (invalid JS). README: integer literals. Fractions also give invalid output (outside: README says integers).
  - proposed fix (NOT applied): Emit "-0x3" (sign before prefix).
  - decision: waiting for the owner

## What could not be migrated, and why
- every function has a Rust form.

Functions only in the dynamic (translator) form, why no typed form: 
- `forOwn`: statement forin
- `extend`: statement forin
- `forEach`: call of a local value
- `hexadecimal`: method toString
- `isBuffer`: module value Buffer not a printable constant
- `isObject`: function used as a value
- `isBigInt`: type not determined
- `isFunction`: type not determined
- `isMap`: function used as a value
- `isSet`: function used as a value
- `jsesc`: assignment to outer variable oldIndent

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `jsesc_rs` in `e2e/out/jsesc/crate/`:
- `src/jsesc/` from the original file `jsesc.js`: forOwn, extend, forEach, fourHexEscape, hexadecimal, isBuffer, isObject, isString, isNumber, isBigInt, isFunction, isMap, isSet, jsesc
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 3 passed, 0 failed.

## Build and test
```
cd e2e/out/jsesc/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh jsesc`

## How the model decided (training log)
- Decisions logged for this library: 125 (state, scores, decision, outcome) in `e2e/out/jsesc/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
