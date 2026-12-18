# MIGRATION REPORT: parse-link-header 2.0.0 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 6.
- Translator form (dynamic Rust, exact copy of JS behaviour): 3 of 6 match the real library on every recorded case.
- Typed form (plain Rust types): 1 of 6 match on every recorded case.
- Proven for all inputs (PROVEN): 1. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 2 of 6 pass. A function that fails any rule is not a pass.
- Not migrated: 3. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 0 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: None.
- Engines used: typed printer from `t4`, translator from `t2`, prover from `pv4`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| hasRel | index | dynamic | TESTED | clean 487/487 | - | - | ok | PASS |
| intoRels | index | none | NONE | - | - | - | - | fail |
| createObjects | index | dynamic | TESTED | clean 816/816 | - | - | ok | PASS |
| parseLink | index | none | NONE | - | - | - | - | fail |
| checkHeader | index | typed | PROVEN | clean 531/531 | clean 396/396 | PROVEN | ok | fail G6 |
| module.exports | index | none | NONE | - | - | - | - | fail |

## The two scores
- Score 1, translator: 3 of 6.
- Score 2, typed Rust: 1 of 6.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- none found by the intent checks.

## What could not be migrated, and why
- `intoRels`: typed: assignment to a member; translator: calls a dependency package (xtend)
- `parseLink`: typed: index of Option<Vec<Option<str>>>; translator: calls a dependency package (url.parse)
- `module.exports`: typed: index of Option<Vec<Option<str>>>; translator: calls parseLink, which cannot be printed (calls a dependency package (url.parse))

Functions only in the dynamic (translator) form, why no typed form: 
- `hasRel`: recursive type
- `createObjects`: assignment to a member

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `parse_link_header_rs` in `e2e/out/parse-link-header/crate/`:
- `src/index/` from the original file `index.js`: hasRel, intoRels, createObjects, parseLink, checkHeader, module.exports
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. No typed function with plain types, so no recorded-case tests.

## Build and test
```
cd e2e/out/parse-link-header/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh parse-link-header`

## How the model decided (training log)
- Decisions logged for this library: 51 (state, scores, decision, outcome) in `e2e/out/parse-link-header/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
