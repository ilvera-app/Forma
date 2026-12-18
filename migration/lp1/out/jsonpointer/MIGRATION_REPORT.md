# MIGRATION REPORT: jsonpointer 5.0.1 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 7.
- Translator form (dynamic Rust, exact copy of JS behaviour): 7 of 7 match the real library on every recorded case.
- Typed form (plain Rust types): 0 of 7 match on every recorded case.
- Proven for all inputs (PROVEN): 0. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 5 of 7 pass. A function that fails any rule is not a pass.
- Not migrated: 0. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 2 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: None.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| escapeReplacer | jsonpointer | dynamic | TESTED | clean 382/382 | - | - | warn | fail G7 |
| untilde | jsonpointer | dynamic | TESTED | clean 439/439 | - | - | ok | PASS |
| setter | jsonpointer | dynamic | TESTED | clean 842/842 | - | - | ok | fail G5 |
| compilePointer | jsonpointer | dynamic | TESTED | clean 525/525 | - | - | ok | PASS |
| get | jsonpointer | dynamic | TESTED | clean 826/826 | - | - | ok | PASS |
| set | jsonpointer | dynamic | TESTED | clean 906/906 | - | - | ok | PASS |
| compile | jsonpointer | dynamic | TESTED | clean 474/474 | - | - | ok | PASS |

## The two scores
- Score 1, translator: 7 of 7.
- Score 2, typed Rust: 0 of 7.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [REAL-OUTSIDE] `get` (jp.nulldoc): input `get(null,"/a")`
  - original gives: `Cannot read properties of null (reading 'a')`
  - why this is unintended: typeof null === "object" passes the guard, then obj[x] throws a raw TypeError.
  - proposed fix (NOT applied): Reject null with the same "Invalid input object." error.
  - decision: waiting for the owner
- [REAL-INSIDE] `get` (jp.proto): input `get({}, "/constructor")`
  - original gives: `function`
  - why this is unintended: get({}, "/constructor") returns Object. set() refuses constructor/prototype/__proto__ but get() has no guard (no hasOwnProperty).
  - proposed fix (NOT applied): Return undefined for non-own properties.
  - decision: waiting for the owner

## What could not be migrated, and why
- every function has a Rust form.

Functions only in the dynamic (translator) form, why no typed form: 
- `escapeReplacer`: statement switch
- `untilde`: function used as a value
- `setter`: function used as a value
- `compilePointer`: type clash str vs Vec<str>
- `get`: type clash str vs Vec<str>
- `set`: type clash str vs Vec<str>
- `compile`: type clash str vs Vec<str>

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `jsonpointer_rs` in `e2e/out/jsonpointer/crate/`:
- `src/jsonpointer/` from the original file `jsonpointer.js`: escapeReplacer, untilde, setter, compilePointer, get, set, compile
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. No typed function with plain types, so no recorded-case tests.

## Build and test
```
cd e2e/out/jsonpointer/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh jsonpointer`

## How the model decided (training log)
- Decisions logged for this library: 60 (state, scores, decision, outcome) in `e2e/out/jsonpointer/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
