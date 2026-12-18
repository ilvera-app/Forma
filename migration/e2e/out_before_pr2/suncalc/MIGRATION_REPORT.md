# MIGRATION REPORT: suncalc 2.1.4 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 28.
- Translator form (dynamic Rust, exact copy of JS behaviour): 14 of 28 match the real library on every recorded case.
- Typed form (plain Rust types): 14 of 28 match on every recorded case.
- Proven for all inputs (PROVEN): 12. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 11 of 28 pass. A function that fails any rule is not a pass.
- Not migrated: 1. Refuted by a real input: 1.
- Suspected bugs in the ORIGINAL: 0 real, 0 design choices, 1 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 10, 'failed': 0}.
- Engines used: typed printer from `t4`, translator from `t2`, prover from `pv4`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| fromJulian | index | typed | PROVEN | clean 509/509 | clean 483/483 | PROVEN | ok | PASS |
| toDays | index | dynamic | UNRESOLVED | unresolved 521/522 | no-cases 0/0 | - | ok | fail G2 |
| deltaT | index | typed | PROVEN | clean 496/496 | clean 451/451 | PROVEN | warn | fail G7 |
| toDaysTT | index | typed | PROVEN | unresolved 520/521 | clean 325/325 | PROVEN | warn | fail G7 |
| azimuth | index | typed | PROVEN | clean 1068/1068 | clean 30/30 | PROVEN | ok | PASS |
| altitude | index | typed | PROVEN | clean 1067/1067 | clean 26/26 | PROVEN | ok | PASS |
| siderealTime | index | typed | PROVEN | clean 784/784 | clean 599/599 | PROVEN | warn | fail G7 |
| astroRefraction | index | typed | PROVEN | clean 509/509 | clean 484/484 | PROVEN | ok | PASS |
| sunCoords | index | typed | PROVEN | clean 508/508 | clean 483/483 | PROVEN | ok | PASS |
| getPosition | index | dynamic | UNRESOLVED | unresolved 887/889 | no-cases 0/0 | - | ok | fail G2 |
| addTime | index | dynamic | TESTED | clean 1028/1028 | - | - | ok | PASS |
| observerAngle | index | typed | PROVEN | clean 513/513 | clean 181/181 | PROVEN | warn | fail G7 |
| wrapPi | index | typed | PROVEN | clean 507/507 | clean 479/479 | PROVEN | ok | PASS |
| solarTransit | index | typed | PROVEN | clean 903/903 | clean 254/254 | PROVEN | ok | PASS |
| getSetJ | index | dynamic | TESTED | clean 111/111 | no-cases 0/0 | - | ok | fail G5 |
| civilMidnight | index | dynamic | UNRESOLVED | unresolved 731/733 | no-cases 0/0 | - | ok | fail G2 |
| solarDayTransit | index | dynamic | UNRESOLVED | unresolved 893/895 | - | - | ok | fail G2 |
| getTimes | index | dynamic | UNRESOLVED | unresolved 1157/1159 | - | - | ok | fail G2,G5 |
| nutationObliquity | index | typed | PROVEN | clean 503/503 | clean 475/475 | PROVEN | ok | PASS |
| moonCoords | index | typed | TESTED | clean 509/509 | clean 483/483 | UNKNOWN | ok | PASS |
| getMoonPosition | index | dynamic | UNRESOLVED | unresolved 927/929 | no-cases 0/0 | - | ok | fail G2,G5 |
| getMoonIllumination | index | dynamic | UNRESOLVED | unresolved 512/513 | no-cases 0/0 | - | ok | fail G2,G5 |
| hoursLater | index | none | REFUTED | refuted 730/741 | no-cases 0/0 | - | - | fail |
| moonHeight | index | dynamic | UNRESOLVED | unresolved 1069/1071 | no-cases 0/0 | - | ok | fail G2 |
| refineMoonCross | index | typed | TESTED | refuted 997/998 | clean 48/48 | UNKNOWN | ok | PASS |
| moonHourAngle | index | dynamic | UNRESOLVED | unresolved 901/903 | no-cases 0/0 | - | ok | fail G2 |
| moonTransit | index | dynamic | UNRESOLVED | unresolved 998/1000 | - | - | ok | fail G2,G5 |
| getMoonTimes | index | dynamic | UNRESOLVED | unresolved 1095/1097 | - | - | ok | fail G2,G5 |

## The two scores
- Score 1, translator: 14 of 28.
- Score 2, typed Rust: 14 of 28.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [FALSE-ALARM] `getTimes` (sc.polar): input `{"d":"2020-11-24T12:42:54.543Z","lat":-68.38760616257787,"lng":-70.86993318982422}`
  - original gives: `[-68.38760616257787,-70.86993318982422,"2020-11-24T12:42:54.543Z","2020-11-24T04:58:03.210Z",null]`
  - why this is unintended: sunset is null because it falls just outside the solar-day window while sunsetStart is inside; d.ts says null when the event does not occur. Flags alwaysUp/Down not required.
  - proposed fix (NOT applied): none proposed
  - decision: waiting for the owner

## What could not be migrated, and why
- `hoursLater`: translator: refuted; typed replay no-cases (0 of 0 differ); translator replay refuted (11 of 741 differ)

Functions only in the dynamic (translator) form, why no typed form: 
- `toDays`: typed replay no-cases
- `getPosition`: typed replay no-cases
- `addTime`: push on a temporary
- `getSetJ`: typed replay no-cases
- `civilMidnight`: typed replay no-cases
- `solarDayTransit`: type clash date vs num
- `getTimes`: type clash date vs num
- `getMoonPosition`: typed replay no-cases
- `getMoonIllumination`: typed replay no-cases
- `moonHeight`: typed replay no-cases
- `moonHourAngle`: typed replay no-cases
- `moonTransit`: number expected, found date
- `getMoonTimes`: type clash date vs num

## Counterexamples found by replay (real inputs)
- `hoursLater` (translator): input `[[], ""]` expected `"date946684800000"` got `"dateNaN"`
- `hoursLater` (translator): input `[[], 0]` expected `"date946684800000"` got `"dateNaN"`
- `refineMoonCross` (translator): input `["1", false, null]` expected `"n-326716.42987467104"` got `"nNaN"`

## Architecture (crate layout)
Crate `suncalc_rs` in `e2e/out/suncalc/crate/`:
- `src/index/` from the original file `index.js`: fromJulian, toDays, deltaT, toDaysTT, azimuth, altitude, siderealTime, astroRefraction, sunCoords, getPosition, addTime, observerAngle, wrapPi, solarTransit, getSetJ, civilMidnight, solarDayTransit, getTimes, nutationObliquity, moonCoords, getMoonPosition, getMoonIllumination, hoursLater, moonHeight, refineMoonCross, moonHourAngle, moonTransit, getMoonTimes
- `src/dynamic.rs`: the exact translator output for the whole library (uses the `jsrt` runtime).
- Each typed function is its own file; module docs name the original file and form; suspected bugs are marked in the docs.
- Tests: `tests/t_*.rs` are made from recorded calls of the REAL library. Result: 10 passed, 0 failed.

## Build and test
```
cd e2e/out/suncalc/crate
cargo build --release
cargo test --release
```
Re-run the whole migration: `e2e/migrate.sh suncalc`

## How the model decided (training log)
- Decisions logged for this library: 290 (state, scores, decision, outcome) in `e2e/out/suncalc/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
