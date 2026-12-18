# MIGRATION REPORT: percentile 1.6.0 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 6.
- Translator form (dynamic Rust, exact copy of JS behaviour): 5 of 6 match the real library on every recorded case.
- Typed form (plain Rust types): 4 of 6 match on every recorded case.
- Proven for all inputs (PROVEN): 0. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 2 of 6 pass. A function that fails any rule is not a pass.
- Not migrated: 0. Refuted by a real input: 0.
- Suspected bugs in the ORIGINAL: 2 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 3, 'failed': 0}.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| lessThanZeroError | index | typed | TESTED | clean 440/440 | clean 47/47 | UNKNOWN | warn | fail G7 |
| greaterThanHundredError | index | typed | TESTED | clean 435/435 | clean 369/369 | UNKNOWN | warn | fail G7 |
| nanError | index | typed | TESTED | clean 424/424 | clean 403/403 | UNKNOWN | warn | fail G7 |
| validateInput | index | dynamic | TESTED | clean 577/577 | - | - | ok | PASS |
| getPsValue | index | typed | TESTED | clean 783/783 | clean 420/420 | SKIPPED | ok | PASS |
| percentile | index | dynamic | UNRESOLVED | unresolved 804/817 | - | - | ok | fail G2 |

## The two scores
- Score 1, translator: 5 of 6.
- Score 2, typed Rust: 4 of 6.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [REAL-OUTSIDE] `percentile` (pc.empty): input `percentile(50,[])`
  - original gives: `undefined`
  - why this is unintended: percentile(50,[]) returns undefined with no error.
  - proposed fix (NOT applied): Throw or document.
  - decision: waiting for the owner
- [REAL-OUTSIDE] `percentile` (pc.null_p): input `null on [3,1,2]`
  - original gives: `undefined`
  - why this is unintended: validateInput accepts p="0", null, false, "" (Number(p)==0) but getPsValue tests p===0 so they return undefined instead of the minimum.
  - proposed fix (NOT applied): Use Number(p) in getPsValue.
  - decision: waiting for the owner

## What could not be migrated, and why
- every function has a Rust form.

Functions only in the dynamic (translator) form, why no typed form: 
- `validateInput`: expression fn
- `percentile`: module value Array not a printable constant

## Counterexamples found by replay (real inputs)
- none.

## Architecture (crate layout)
Crate `percentile_rs` in `e2e/out/percentile/crate/`:
- `src/index/` from the original file `lib/index.js`: lessThanZeroError, greaterThanHundredError, nanError, validateInput, getPsValue, percentile
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 3 passed, 0 failed.

## Build and test
```
cd e2e/out/percentile/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh percentile`

## How the model decided (training log)
- Decisions logged for this library: 64 (state, scores, decision, outcome) in `e2e/out/percentile/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
