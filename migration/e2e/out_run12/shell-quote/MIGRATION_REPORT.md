# MIGRATION REPORT: shell-quote 1.12.0 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 8.
- Translator form (dynamic Rust, exact copy of JS behaviour): 4 of 8 match the real library on every recorded case.
- Typed form (plain Rust types): 0 of 8 match on every recorded case.
- Proven for all inputs (PROVEN): 0. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 3 of 8 pass. A function that fails any rule is not a pass.
- Not migrated: 1. Refuted by a real input: 1.
- Suspected bugs in the ORIGINAL: 1 real, 0 design choices, 1 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: None.
- Engines used: typed printer from `t4`, translator from `t2`, prover from `pv4`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| matchAll | parse | dynamic | TESTED | clean 769/769 | - | - | ok | PASS |
| getVar | parse | dynamic | UNRESOLVED | unresolved 915/1002 | - | - | ok | fail G2 |
| expandAnsiCEscape | parse | dynamic | TESTED | clean 880/880 | - | - | ok | fail G5 |
| expandAnsiC | parse | dynamic | TESTED | clean 490/490 | - | - | ok | PASS |
| closesAnsiC | parse | none | REFUTED | refuted 713/727 | - | - | - | fail |
| parseInternal | parse | dynamic | UNRESOLVED | unresolved 970/972 | - | - | ok | fail G2,G5 |
| module.exports | parse | dynamic | UNRESOLVED | unresolved 398/916 | - | - | ok | fail G2 |
| module.exports | quote | dynamic | TESTED | clean 593/593 | - | - | ok | PASS |

## The two scores
- Score 1, translator: 4 of 8.
- Score 2, typed Rust: 0 of 8.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [REAL-INSIDE] `quote/parse` (sq.roundtrip): input `[")b]*(]"]`
  - original gives: `[{"op":"glob","pattern":")b]*(]"}] via \)b\]\*\(\]`
  - why this is unintended: parse sets isGlob before checking the escape flag (parse.js line 264), so an escaped \* or \? is reported as {op:"glob"}. quote() escapes * ? so parse(quote([s])) is not [s].
  - proposed fix (NOT applied): Compute isGlob only when not escaped.
  - decision: waiting for the owner
- [FALSE-ALARM] `parse` (sq.bash_parse): input `"\\"`
  - original gives: `"[x][]"`
  - why this is unintended: Only a dangling trailing backslash differs (bash treats it as line continuation). Garbage input; oracle artefact.
  - proposed fix (NOT applied): none proposed
  - decision: waiting for the owner

## What could not be migrated, and why
- `closesAnsiC`: typed: field assignment on a temporary; translator: refuted; translator replay refuted (14 of 727 differ)

Functions only in the dynamic (translator) form, why no typed form: 
- `matchAll`: method exec
- `getVar`: call of a local value
- `expandAnsiCEscape`: module value String not a printable constant
- `expandAnsiC`: replace callback with more parameters
- `parseInternal`: expression new
- `module.exports`: throw inside a callback
- `module.exports`: throw inside a callback

## Counterexamples found by replay (real inputs)
- `closesAnsiC` (translator): input `["$'a\\", -7]` expected `"F"` got `"throw err(TypeError:Cannot read properties of null (reading '1'))"`
- `closesAnsiC` (translator): input `["$'a\\", -1]` expected `"F"` got `"throw err(TypeError:Cannot read properties of null (reading '1'))"`

## Architecture (crate layout)
Crate `shell_quote_rs` in `e2e/out/shell-quote/crate/`:
- `src/parse/` from the original file `parse.js`: matchAll, getVar, expandAnsiCEscape, expandAnsiC, closesAnsiC, parseInternal, module.exports
- `src/quote/` from the original file `quote.js`: module.exports
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. No typed function with plain types, so no recorded-case tests.

## Build and test
```
cd e2e/out/shell-quote/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh shell-quote`

## How the model decided (training log)
- Decisions logged for this library: 69 (state, scores, decision, outcome) in `e2e/out/shell-quote/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
