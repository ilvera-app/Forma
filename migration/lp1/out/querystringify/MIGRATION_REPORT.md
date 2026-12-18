# MIGRATION REPORT: querystringify 2.2.0 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 4.
- Translator form (dynamic Rust, exact copy of JS behaviour): 2 of 4 match the real library on every recorded case.
- Typed form (plain Rust types): 0 of 4 match on every recorded case.
- Proven for all inputs (PROVEN): 0. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 1 of 4 pass. A function that fails any rule is not a pass.
- Not migrated: 1. Refuted by a real input: 1.
- Suspected bugs in the ORIGINAL: 1 real, 1 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: None.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| decode | index | dynamic | TESTED | clean 442/442 | - | - | warn | fail G6,G7 |
| encode | index | dynamic | UNRESOLVED | unresolved 493/494 | - | - | warn | fail G2,G6,G7 |
| querystring | index | none | REFUTED | refuted 471/474 | - | - | - | fail |
| querystringify | index | dynamic | TESTED | clean 877/877 | - | - | ok | PASS |

## The two scores
- Score 1, translator: 2 of 4.
- Score 2, typed Rust: 0 of 4.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [DESIGN] `stringify/parse` (qs.roundtrip_proto): input `{"__proto__":"v"}`
  - original gives: `{}`
  - why this is unintended: parse uses `key in result` so keys like constructor/toString/__proto__ are dropped. Source comment says this is on purpose (security), but it also drops legit keys.
  - proposed fix (NOT applied): Use hasOwnProperty plus a null-prototype result object.
  - decision: waiting for the owner
- [REAL-INSIDE] `stringify/parse` (qs.emptykey): input `{"":"v"}`
  - original gives: `{"v":""} via =v`
  - why this is unintended: stringify({"":"v"}) gives "=v"; parse regex needs 1+ key chars so "=v" parses as {v:""}: key and value swapped.
  - proposed fix (NOT applied): Parse "=v" as key "" value "v" (or have stringify skip empty keys).
  - decision: waiting for the owner

## What could not be migrated, and why
- `querystring`: typed: regex method exec (flags unknown); translator: refuted; translator replay refuted (3 of 474 differ)

Functions only in the dynamic (translator) form, why no typed form: 
- `decode`: statement try
- `encode`: statement try
- `querystringify`: statement forin

## Counterexamples found by replay (real inputs)
- `querystring` (translator): input `["constructor"]` expected `"{}"` got `"{\"constructor\":s\"\"}"`
- `querystring` (translator): input `["__proto__"]` expected `"{}"` got `"{\"__proto__\":s\"\"}"`

## Architecture (crate layout)
Crate `querystringify_rs` in `e2e/out/querystringify/crate/`:
- `src/index/` from the original file `index.js`: decode, encode, querystring, querystringify
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. No typed function with plain types, so no recorded-case tests.

## Build and test
```
cd e2e/out/querystringify/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh querystringify`

## How the model decided (training log)
- Decisions logged for this library: 37 (state, scores, decision, outcome) in `e2e/out/querystringify/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
