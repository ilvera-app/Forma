# MIGRATION REPORT: word-wrap 1.2.5 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 4.
- Translator form (dynamic Rust, exact copy of JS behaviour): 4 of 4 match the real library on every recorded case.
- Typed form (plain Rust types): 2 of 4 match on every recorded case.
- Proven for all inputs (PROVEN): 1. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 4 of 4 pass. A function that fails any rule is not a pass.
- Not migrated: 0. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 0 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 2, 'failed': 0}.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| trimEnd | index | typed | TESTED | clean 523/523 | clean 379/379 | SKIPPED | ok | PASS |
| trimTabAndSpaces | index | dynamic | TESTED | clean 429/429 | - | - | ok | PASS |
| identity | index | typed | PROVEN | clean 509/509 | clean 210/210 | PROVEN | ok | PASS |
| module.exports | index | dynamic | TESTED | clean 740/740 | - | - | ok | PASS |

## The two scores
- Score 1, translator: 4 of 4.
- Score 2, typed Rust: 2 of 4.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- none found by the intent checks.

## What could not be migrated, and why
- every function has a Rust form.

Functions only in the dynamic (translator) form, why no typed form: 
- `trimTabAndSpaces`: expression fn
- `module.exports`: function used as a value

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `word_wrap_rs` in `e2e/out/word-wrap/crate/`:
- `src/index/` from the original file `index.js`: trimEnd, trimTabAndSpaces, identity, module.exports
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 2 passed, 0 failed.

## Build and test
```
cd e2e/out/word-wrap/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh word-wrap`

## How the model decided (training log)
- Decisions logged for this library: 41 (state, scores, decision, outcome) in `e2e/out/word-wrap/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
