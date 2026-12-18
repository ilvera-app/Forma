# MIGRATION REPORT: kind-of 6.0.3 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 10.
- Translator form (dynamic Rust, exact copy of JS behaviour): 9 of 10 match the real library on every recorded case.
- Typed form (plain Rust types): 0 of 10 match on every recorded case.
- Proven for all inputs (PROVEN): 0. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 7 of 10 pass. A function that fails any rule is not a pass.
- Not migrated: 1. Refuted by a real input: 1.
- Suspected bugs in the ORIGINAL: 0 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: None.
- Engines used: typed printer from `t4`, translator from `t2`, prover from `pv4`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| ctorName | index | none | REFUTED | refuted 525/527 | - | - | - | fail |
| isArray | index | dynamic | TESTED | clean 513/513 | - | - | ok | PASS |
| isError | index | dynamic | TESTED | clean 519/519 | - | - | ok | PASS |
| isDate | index | dynamic | TESTED | clean 530/530 | - | - | ok | PASS |
| isRegexp | index | dynamic | TESTED | clean 530/530 | - | - | ok | PASS |
| isGeneratorFn | index | dynamic | TESTED | clean 899/899 | - | - | ok | PASS |
| isGeneratorObj | index | dynamic | TESTED | clean 530/530 | - | - | ok | PASS |
| isArguments | index | dynamic | TESTED | clean 526/526 | - | - | ok | fail G6 |
| isBuffer | index | dynamic | TESTED | clean 492/492 | - | - | ok | PASS |
| module.exports | index | dynamic | TESTED | clean 496/496 | - | - | warn | fail G7 |

## The two scores
- Score 1, translator: 9 of 10.
- Score 2, typed Rust: 0 of 10.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- none found by the intent checks.

## What could not be migrated, and why
- `ctorName`: typed: type not determined; translator: refuted; translator replay refuted (2 of 527 differ)

Functions only in the dynamic (translator) form, why no typed form: 
- `isArray`: module value Array not a printable constant
- `isError`: module value Error not a printable constant
- `isDate`: module value Date not a printable constant
- `isRegexp`: module value RegExp not a printable constant
- `isGeneratorFn`: type not determined
- `isGeneratorObj`: type not determined
- `isArguments`: type clash str vs {callee:?}
- `isBuffer`: type clash {isBuffer:?} vs bool
- `module.exports`: void

## Counterexamples found by replay (real inputs)
- `ctorName` (translator): input `[{"$r": ["a", "g"]}]` expected `"s\"RegExp\""` got `"N"`

## Architecture (crate layout)
Crate `kind_of_rs` in `e2e/out/kind-of/crate/`:
- `src/index/` from the original file `index.js`: ctorName, isArray, isError, isDate, isRegexp, isGeneratorFn, isGeneratorObj, isArguments, isBuffer, module.exports
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. No typed function with plain types, so no recorded-case tests.

## Build and test
```
cd e2e/out/kind-of/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh kind-of`

## How the model decided (training log)
- Decisions logged for this library: 85 (state, scores, decision, outcome) in `e2e/out/kind-of/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
