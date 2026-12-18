# MIGRATION REPORT: leb128 0.0.5 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 10.
- Translator form (dynamic Rust, exact copy of JS behaviour): 0 of 10 match the real library on every recorded case.
- Typed form (plain Rust types): 0 of 10 match on every recorded case.
- Proven for all inputs (PROVEN): 0. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 0 of 10 pass. A function that fails any rule is not a pass.
- Not migrated: 10. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 1 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: None.
- Engines used: typed printer from `t4`, translator from `t2`, prover from `pv4`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| read | unsigned | none | NONE | - | - | - | - | fail |
| readBn | unsigned | none | NONE | - | - | - | - | fail |
| write | unsigned | none | NONE | - | - | - | - | fail |
| encode | unsigned | none | NONE | - | - | - | - | fail |
| decode | unsigned | none | NONE | - | - | - | - | fail |
| read | signed | none | NONE | - | - | - | - | fail |
| readBn | signed | none | NONE | - | - | - | - | fail |
| write | signed | none | NONE | - | - | - | - | fail |
| encode | signed | none | NONE | - | - | - | - | fail |
| decode | signed | none | NONE | - | - | - | - | fail |

## The two scores
- Score 1, translator: 0 of 10.
- Score 2, typed Rust: 0 of 10.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [REAL-OUTSIDE] `decode` (leb.truncated): input `80`
  - original gives: `"0"`
  - why this is unintended: decode of bytes whose last byte has the continuation bit reads undefined and returns "0" (unsigned) instead of failing.
  - proposed fix (NOT applied): Throw on end of input.
  - decision: waiting for the owner

## What could not be migrated, and why
- `read`: typed: not in typed results; translator: calls readBn, which cannot be printed (calls a dependency package (new Bn))
- `readBn`: typed: not in typed results; translator: calls a dependency package (new Bn)
- `write`: typed: not in typed results; translator: calls a dependency package (new Bn)
- `encode`: typed: not in typed results; translator: calls a dependency package (new Pipe)
- `decode`: typed: not in typed results; translator: calls a dependency package (new Pipe)
- `read`: typed: not in typed results; translator: calls readBn, which cannot be printed (calls a dependency package (new Bn))
- `readBn`: typed: not in typed results; translator: calls a dependency package (new Bn)
- `write`: typed: not in typed results; translator: calls a dependency package (new Bn)
- `encode`: typed: not in typed results; translator: calls a dependency package (new Pipe)
- `decode`: typed: not in typed results; translator: calls a dependency package (new Pipe)

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `leb128_rs` in `e2e/out/leb128/crate/`:
- `src/unsigned/` from the original file `unsigned.js`: read, readBn, write, encode, decode
- `src/signed/` from the original file `signed.js`: read, readBn, write, encode, decode
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. No typed function with plain types, so no recorded-case tests.

## Build and test
```
cd e2e/out/leb128/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh leb128`

## How the model decided (training log)
- Decisions logged for this library: 75 (state, scores, decision, outcome) in `e2e/out/leb128/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
