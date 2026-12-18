# MIGRATION REPORT: color-diff 1.4.0 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 10.
- Translator form (dynamic Rust, exact copy of JS behaviour): 5 of 10 match the real library on every recorded case.
- Typed form (plain Rust types): 5 of 10 match on every recorded case.
- Proven for all inputs (PROVEN): 2. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 2 of 10 pass. A function that fails any rule is not a pass.
- Not migrated: 2. Refuted by a real input: 2.
- Suspected bugs in the ORIGINAL: 0 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 3, 'failed': 0}.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| ciede2000 | diff | dynamic | TESTED | clean 824/824 | - | - | ok | fail G5 |
| degrees | diff | typed | PROVEN | clean 454/454 | clean 429/429 | PROVEN | warn | fail G7 |
| radians | diff | typed | PROVEN | clean 454/454 | clean 430/430 | PROVEN | warn | fail G7 |
| hpF | diff | typed | TESTED | skipped 0/0 | clean 594/594 | SKIPPED | warn | fail G7 |
| dhpF | diff | typed | TESTED | skipped 0/0 | clean 647/647 | SKIPPED | warn | fail G7 |
| aHpF | diff | typed | TESTED | skipped 0/0 | clean 649/649 | SKIPPED | warn | fail G7 |
| rgbaToLab | convert | none | REFUTED | refuted 730/731 | - | - | - | fail |
| rgbToXyz | convert | none | REFUTED | refuted 553/555 | - | - | - | fail |
| xyzToLab | convert | dynamic | TESTED | clean 554/554 | no-cases 0/0 | - | ok | PASS |
| normalize | convert | dynamic | TESTED | clean 564/564 | - | - | ok | PASS |

## The two scores
- Score 1, translator: 5 of 10.
- Score 2, typed Rust: 5 of 10.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- none found by the intent checks.

## What could not be migrated, and why
- `rgbaToLab`: typed: binary in; translator: refuted; translator replay refuted (1 of 731 differ)
- `rgbToXyz`: typed: TYPED-MISMATCH; translator: refuted; translator replay refuted (2 of 555 differ)

Functions only in the dynamic (translator) form, why no typed form: 
- `ciede2000`: binary in
- `xyzToLab`: typed replay no-cases
- `normalize`: binary in

## Counterexamples found by replay (real inputs)
- `rgbaToLab` (translator): input `[{"$o": [["R", 7], ["G", 41], ["B", 23]]}, {"$o": [["r", 0], ["g", 0], ["b", 0]]}]` expected `"{\"L\":n13.785337574855316,\"a\":n-17.55251203773017,\"b\":n8.344844965504977}"` got `"{\"L\":n13.785337574855316,\"a\":n-17.552512037730185,\"b\":n8.344844965504977}"`
- `rgbToXyz` (translator): input `[{"$o": [["R", 7], ["G", 41], ["B", 23]]}]` expected `"{\"X\":n1.0352149572285623,\"Y\":n1.6929089930772643,\"Z\":n1.0828136962824102}"` got `"{\"X\":n1.035214957228562,\"Y\":n1.692908993077264,\"Z\":n1.08281369628241}"`
- `rgbToXyz` (translator): input `[{"$o": [["R", 67], ["G", 59], ["B", 41]]}]` expected `"{\"X\":n4.278942196395521,\"Y\":n4.481316439121497,\"Z\":n2.737277284150323}"` got `"{\"X\":n4.278942196395521,\"Y\":n4.481316439121497,\"Z\":n2.7372772841503226}"`

## Architecture (crate layout)
Crate `color_diff_rs` in `e2e/out/color-diff/crate/`:
- `src/diff/` from the original file `lib/diff.js`: ciede2000, degrees, radians, hpF, dhpF, aHpF
- `src/convert/` from the original file `lib/convert.js`: rgbaToLab, rgbToXyz, xyzToLab, normalize
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 3 passed, 0 failed.

## Build and test
```
cd e2e/out/color-diff/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh color-diff`

## How the model decided (training log)
- Decisions logged for this library: 102 (state, scores, decision, outcome) in `e2e/out/color-diff/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
