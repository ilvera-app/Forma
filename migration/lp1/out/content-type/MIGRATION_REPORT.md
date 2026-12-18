# MIGRATION REPORT: content-type 3.1.1 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 8.
- Translator form (dynamic Rust, exact copy of JS behaviour): 5 of 8 match the real library on every recorded case.
- Typed form (plain Rust types): 3 of 8 match on every recorded case.
- Proven for all inputs (PROVEN): 0. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 5 of 8 pass. A function that fails any rule is not a pass.
- Not migrated: 0. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 0 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 2, 'failed': 0}.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| isTypeValid | index | typed | TESTED | skipped 0/0 | clean 278/278 | SKIPPED | warn | fail G7 |
| isTokenValid | index | dynamic | TESTED | clean 852/852 | refuted 679/681 | - | ok | PASS |
| isTokenCode | index | typed | TESTED | refuted 481/482 | clean 273/273 | UNKNOWN | ok | PASS |
| parameterValue | index | dynamic | TESTED | clean 493/493 | - | - | ok | PASS |
| format | index | dynamic | TESTED | clean 461/461 | - | - | ok | PASS |
| parse | index | dynamic | TESTED | clean 237/237 | - | - | ok | fail G5 |
| parseParameters | index | dynamic | TESTED | clean 205/205 | - | - | ok | fail G5 |
| unescapeQuotedPairs | index | typed | TESTED | skipped 0/0 | clean 99/99 | SKIPPED | ok | PASS |

## The two scores
- Score 1, translator: 5 of 8.
- Score 2, typed Rust: 3 of 8.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- none found by the intent checks.

## What could not be migrated, and why
- every function has a Rust form.

Functions only in the dynamic (translator) form, why no typed form: 
- `isTokenValid`: typed replay refuted
- `parameterValue`: TYPED-MISMATCH
- `format`: module value Object not a printable constant
- `parse`: expression opt-chain
- `parseParameters`: expression new

## Counterexamples found by replay (real inputs)
- `isTokenValid` (typed): input `[")[\ud83d\ude00!#$%&'*+-.^_`|~", 4, null]` expected `{"ok": false}` got `{"ok": true}`
- `isTokenValid` (typed): input `["\"!#$%&'*+-.^_`|~", 2, null]` expected `{"ok": false}` got `{"ok": true}`
- `isTokenCode` (translator): input `["__proto__"]` expected `"throw err(TypeError:Method %TypedArray%.prototype.join called on incompatible receiver [object Obje` got `"F"`

## Architecture (crate layout)
Crate `content_type_rs` in `e2e/out/content-type/crate/`:
- `src/index/` from the original file `dist/index.js`: isTypeValid, isTokenValid, isTokenCode, parameterValue, format, parse, parseParameters, unescapeQuotedPairs
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 2 passed, 0 failed.

## Build and test
```
cd e2e/out/content-type/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh content-type`

## How the model decided (training log)
- Decisions logged for this library: 78 (state, scores, decision, outcome) in `e2e/out/content-type/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
