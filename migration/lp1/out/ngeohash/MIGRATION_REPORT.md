# MIGRATION REPORT: ngeohash 0.6.4 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 15.
- Translator form (dynamic Rust, exact copy of JS behaviour): 11 of 15 match the real library on every recorded case.
- Typed form (plain Rust types): 5 of 15 match on every recorded case.
- Proven for all inputs (PROVEN): 1. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 8 of 15 pass. A function that fails any rule is not a pass.
- Not migrated: 1. Refuted by a real input: 1.
- Suspected bugs in the ORIGINAL: 2 real, 0 design choices, 0 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 4, 'failed': 0}.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| encode | main_mod | dynamic | TESTED | clean 568/568 | - | - | ok | fail G6 |
| encode_int | main_mod | typed | TESTED | skipped 0/0 | clean 453/453 | SKIPPED | warn | fail G7 |
| decode_bbox | main_mod | dynamic | TESTED | clean 535/535 | - | - | ok | PASS |
| decode_bbox_int | main_mod | typed | TESTED | clean 766/766 | clean 263/263 | SKIPPED | ok | PASS |
| get_bit | main_mod | typed | TESTED | clean 776/776 | clean 594/594 | UNKNOWN | ok | PASS |
| decode | main_mod | dynamic | TESTED | clean 507/507 | - | - | ok | PASS |
| decode_int | main_mod | dynamic | TESTED | clean 875/875 | - | - | ok | PASS |
| neighbor | main_mod | none | REFUTED | refuted 833/834 | - | - | - | fail |
| neighbor_int | main_mod | dynamic | TESTED | clean 1007/1007 | - | - | ok | PASS |
| neighbors | main_mod | dynamic | TESTED | clean 511/511 | - | - | ok | PASS |
| neighbors_int | main_mod | dynamic | TESTED | clean 835/835 | - | - | ok | PASS |
| bboxes | main_mod | dynamic | TESTED | clean 82/82 | - | - | ok | fail G5 |
| bboxes_int | main_mod | dynamic | TESTED | clean 142/142 | - | - | ok | fail G5 |
| ensure_valid_lon | main_mod | typed | TESTED | skipped 0/0 | clean 406/406 | UNKNOWN | warn | fail G7 |
| ensure_valid_lat | main_mod | typed | PROVEN | skipped 0/0 | clean 406/406 | PROVEN | warn | fail G7 |

## The two scores
- Score 1, translator: 11 of 15.
- Score 2, typed Rust: 5 of 15.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [REAL-OUTSIDE] `encode` (gh.badinput): input `["100","0"]`
  - original gives: `gzzzzz`
  - why this is unintended: encode never validates: lat 100, lon 200, NaN return a hash silently.
  - proposed fix (NOT applied): Throw or clamp explicitly; reject NaN.
  - decision: waiting for the owner
- [REAL-INSIDE] `neighbors` (gh.pole_neighbors): input `hash czbzu (lat 89.99)`
  - original gives: `neighbors=czbzu,czbzv,czbzv,czbzt,czbzs,czbze,czbzg,czbzg ; north/south neighbour=czbzu`
  - why this is unintended: neighbor() clamps latitude to +-90 so the north neighbour of a top-row cell encodes back to the SAME cell; neighbors() then lists the cell itself and duplicates.
  - proposed fix (NOT applied): Drop or mark non-existent polar neighbours (return null) instead of the cell itself.
  - decision: waiting for the owner

## What could not be migrated, and why
- `neighbor`: typed: .length on an undetermined type; translator: refuted; translator replay refuted (1 of 834 differ)

Functions only in the dynamic (translator) form, why no typed form: 
- `encode`: type clash str vs Option<num>
- `decode_bbox`: string method toLowerCase
- `decode`: .length on an undetermined type
- `decode_int`: + on Option<num>
- `neighbor_int`: + on Option<num>
- `neighbors`: .length on an undetermined type
- `neighbors_int`: + on Option<num>
- `bboxes`: type clash str vs Option<num>
- `bboxes_int`: + on Option<num>

## Counterexamples found by replay (real inputs)
- `neighbor` (translator): input `["numberOfChars must be strictly positivebboxes", "a\u0085b"]` expected `"s\"000000000000000000000000000000000000000000000\""` got `"s\"nbjb520b1002h0jbh80b4000000000000000000000000\""`

## Architecture (crate layout)
Crate `ngeohash_rs` in `e2e/out/ngeohash/crate/`:
- `src/main_mod/` from the original file `main.js`: encode, encode_int, decode_bbox, decode_bbox_int, get_bit, decode, decode_int, neighbor, neighbor_int, neighbors, neighbors_int, bboxes, bboxes_int, ensure_valid_lon, ensure_valid_lat
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 4 passed, 0 failed.

## Build and test
```
cd e2e/out/ngeohash/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh ngeohash`

## How the model decided (training log)
- Decisions logged for this library: 142 (state, scores, decision, outcome) in `e2e/out/ngeohash/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
