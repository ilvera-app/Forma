# MIGRATION REPORT: tinyduration 3.4.1 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 5.
- Translator form (dynamic Rust, exact copy of JS behaviour): 3 of 5 match the real library on every recorded case.
- Typed form (plain Rust types): 1 of 5 match on every recorded case.
- Proven for all inputs (PROVEN): 1. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 4 of 5 pass. A function that fails any rule is not a pass.
- Not migrated: 0. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 1 real, 0 design choices, 1 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 1, 'failed': 0}.
- Engines used: typed printer from `t4`, translator from `t2`, prover from `pv4`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| r | index | typed | PROVEN | unresolved 892/896 | clean 64/64 | PROVEN | ok | PASS |
| parseNum | index | dynamic | TESTED | clean 455/455 | - | - | ok | PASS |
| parse | index | dynamic | TESTED | clean 552/552 | - | - | ok | PASS |
| s | index | dynamic | UNRESOLVED | unresolved 825/827 | - | - | ok | fail G2 |
| serialize | index | dynamic | TESTED | clean 542/542 | - | - | ok | PASS |

## The two scores
- Score 1, translator: 3 of 5.
- Score 2, typed Rust: 1 of 5.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [FALSE-ALARM] `parse/serialize` (td.roundtrip): input `{"years":0,"negative":true}`
  - original gives: `{"seconds":0} via PT0S`
  - why this is unintended: {years:0,negative:true} serialises to PT0S: negative zero has no meaning. Harmless.
  - proposed fix (NOT applied): none proposed
  - decision: waiting for the owner
- [REAL-INSIDE] `parse` (td.reject_invalid): input `P1Dxyz`
  - original gives: `{"days":1}`
  - why this is unintended: Regex in tinyduration dist/index.js has no ^ or $ anchors, so junk before/after and repeated or out-of-order units are ignored. README: throws InvalidDurationError for invalid strings.
  - proposed fix (NOT applied): Anchor the regex (^...$) and reject duplicate/out-of-order units.
  - decision: waiting for the owner

## What could not be migrated, and why
- every function has a Rust form.

Functions only in the dynamic (translator) form, why no typed form: 
- `parseNum`: string method replace
- `parse`: regex method exec (stateful regex)
- `s`: method toString on an undetermined type
- `serialize`: method toString on an undetermined type

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `tinyduration_rs` in `e2e/out/tinyduration/crate/`:
- `src/index/` from the original file `dist/index.js`: r, parseNum, parse, s, serialize
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 1 passed, 0 failed.

## Build and test
```
cd e2e/out/tinyduration/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh tinyduration`

## How the model decided (training log)
- Decisions logged for this library: 48 (state, scores, decision, outcome) in `e2e/out/tinyduration/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
