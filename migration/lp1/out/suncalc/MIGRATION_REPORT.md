# MIGRATION REPORT: suncalc 2.1.4 (JavaScript to Rust)

Made by the e2e migration model (a thinking loop over a concept graph; see e2e/mind.py). Plain words. A failure is shown as a failure.

## In short
- Functions found: 28.
- Translator form (dynamic Rust, exact copy of JS behaviour): 12 of 28 match the real library on every recorded case.
- Typed form (plain Rust types): 10 of 28 match on every recorded case.
- Proven for all inputs (PROVEN): 2. Proven only inside bounds (BOUNDED): 0. Everything else with a form is only TESTED.
- Gate (fmt + clippy + replay + anti-cheat rules): 5 of 28 pass. A function that fails any rule is not a pass.
- Not migrated: 3. Refuted by a real input: 1.
- Suspected bugs in the ORIGINAL: 0 real, 0 design choices, 1 false alarms. Nothing was fixed; the owner decides.
- Crate builds: True. rustfmt clean: True. Recorded-case tests: {'passed': 10, 'failed': 0}.
- Engines used: typed printer from `t2`, translator from `t2`, prover from `p2`.

## Level words
PROVEN = formal proof for all inputs of the printed types. BOUNDED = proof inside stated bounds. TESTED = recorded cases only. REFUTED = a real input where Rust and the real library differ. NONE = no Rust form.

## Every function

| function | module | exposed form | level | translator replay | typed replay | proof | clippy | gate |
|---|---|---|---|---|---|---|---|---|
| fromJulian | index | dynamic | TESTED | clean 509/509 | refuted 0/483 | - | ok | PASS |
| toDays | index | dynamic | UNRESOLVED | unresolved 521/522 | no-cases 0/0 | - | ok | fail G2 |
| deltaT | index | typed | TESTED | skipped 0/0 | clean 451/451 | SKIPPED | warn | fail G7 |
| toDaysTT | index | typed | TESTED | skipped 0/0 | clean 325/325 | SKIPPED | warn | fail G7 |
| azimuth | index | typed | TESTED | clean 1068/1068 | clean 30/30 | SKIPPED | ok | PASS |
| altitude | index | typed | TESTED | clean 1067/1067 | clean 26/26 | SKIPPED | ok | PASS |
| siderealTime | index | typed | PROVEN | clean 784/784 | clean 599/599 | PROVEN | warn | fail G7 |
| astroRefraction | index | typed | TESTED | clean 509/509 | clean 484/484 | UNKNOWN | ok | PASS |
| sunCoords | index | dynamic | TESTED | clean 508/508 | refuted 0/483 | - | ok | fail G5 |
| getPosition | index | dynamic | UNRESOLVED | unresolved 887/889 | no-cases 0/0 | - | ok | fail G2 |
| addTime | index | dynamic | TESTED | clean 1028/1028 | - | - | ok | PASS |
| observerAngle | index | typed | PROVEN | clean 513/513 | clean 181/181 | PROVEN | warn | fail G7 |
| wrapPi | index | typed | TESTED | clean 507/507 | clean 479/479 | UNKNOWN | warn | fail G7 |
| solarTransit | index | typed | TESTED | skipped 0/0 | clean 254/254 | SKIPPED | warn | fail G7 |
| getSetJ | index | dynamic | TESTED | clean 111/111 | - | - | ok | fail G5 |
| civilMidnight | index | dynamic | UNRESOLVED | unresolved 731/733 | no-cases 0/0 | - | ok | fail G2 |
| solarDayTransit | index | dynamic | UNRESOLVED | unresolved 893/895 | - | - | ok | fail G2 |
| getTimes | index | dynamic | UNRESOLVED | unresolved 1157/1159 | - | - | ok | fail G2,G5 |
| nutationObliquity | index | dynamic | TESTED | clean 503/503 | refuted 0/475 | - | ok | fail G5 |
| moonCoords | index | dynamic | TESTED | clean 509/509 | refuted 0/483 | - | ok | fail G5 |
| getMoonPosition | index | dynamic | UNRESOLVED | unresolved 927/929 | no-cases 0/0 | - | ok | fail G2,G5 |
| getMoonIllumination | index | dynamic | UNRESOLVED | unresolved 512/513 | refuted 0/1 | - | ok | fail G2,G5 |
| hoursLater | index | none | REFUTED | refuted 730/741 | no-cases 0/0 | - | - | fail |
| moonHeight | index | none | NONE | - | no-cases 0/0 | - | - | fail |
| refineMoonCross | index | typed | TESTED | - | clean 48/48 | SKIPPED | warn | fail G7 |
| moonHourAngle | index | none | NONE | - | no-cases 0/0 | - | - | fail |
| moonTransit | index | dynamic | UNRESOLVED | unresolved 998/1000 | - | - | ok | fail G2,G5 |
| getMoonTimes | index | dynamic | UNRESOLVED | unresolved 1095/1097 | - | - | ok | fail G2,G5 |

## The two scores
- Score 1, translator: 12 of 28.
- Score 2, typed Rust: 10 of 28.
- A replay counts a function only if it ran at least one recorded case and had 0 differences. Cases the Rust side cannot hold are skipped, never counted as passes.

## Suspected bugs in the original library (kept as they are; waiting for the owner)
- [FALSE-ALARM] `getTimes` (sc.polar): input `{"d":"2020-11-24T12:42:54.543Z","lat":-68.38760616257787,"lng":-70.86993318982422}`
  - original gives: `[-68.38760616257787,-70.86993318982422,"2020-11-24T12:42:54.543Z","2020-11-24T04:58:03.210Z",null]`
  - why this is unintended: sunset is null because it falls just outside the solar-day window while sunsetStart is inside; d.ts says null when the event does not occur. Flags alwaysUp/Down not required.
  - proposed fix (NOT applied): none proposed
  - decision: waiting for the owner

## What could not be migrated, and why
- `hoursLater`: translator: refuted; typed replay no-cases (0 of 0 differ); translator replay refuted (11 of 741 differ)
- `moonHeight`: translator: policy skipped translator form; typed replay no-cases (0 of 0 differ)
- `moonHourAngle`: translator: policy skipped translator form; typed replay no-cases (0 of 0 differ)

Functions only in the dynamic (translator) form, why no typed form: 
- `fromJulian`: typed replay refuted
- `toDays`: typed replay no-cases
- `sunCoords`: typed replay refuted
- `getPosition`: typed replay no-cases
- `addTime`: type clash num vs str
- `getSetJ`: function can fall off the end (undefined result)
- `civilMidnight`: typed replay no-cases
- `solarDayTransit`: type clash num vs Option<?>
- `getTimes`: type clash num vs Option<?>
- `nutationObliquity`: typed replay refuted
- `moonCoords`: typed replay refuted
- `getMoonPosition`: typed replay no-cases
- `getMoonIllumination`: typed replay refuted
- `moonTransit`: number expected, found date
- `getMoonTimes`: type clash num vs Option<?>

## Counterexamples found by replay (real inputs)
- `fromJulian` (typed): input `[18]` expected `{"ok": {"$d": -210865204800000}}` got `{"$throw": {"name": "DECODE", "msg": "type date", "engine": false}}`
- `fromJulian` (typed): input `[3]` expected `{"ok": {"$d": -210866500800000}}` got `{"$throw": {"name": "DECODE", "msg": "type date", "engine": false}}`
- `sunCoords` (typed): input `[18]` expected `{"ok": {"$o": [["ra", -1.0325552502865527], ["dec", -0.3563382677416983], ["lon", 5.213526618282379]` got `{"$throw": {"name": "DECODE", "msg": "type {ra:num,dec:num,lon:num}", "engine": false}}`
- `sunCoords` (typed): input `[3]` expected `{"ok": {"$o": [["ra", -1.3161772272159293], ["dec", -0.39724167386467635], ["lon", 4.946793232615658` got `{"$throw": {"name": "DECODE", "msg": "type {ra:num,dec:num,lon:num}", "engine": false}}`
- `nutationObliquity` (typed): input `[18]` expected `{"ok": {"$o": [["dpsi", 0.004023575289161663], ["eps", 0.4050282364185664]]}}` got `{"$throw": {"name": "DECODE", "msg": "type {dpsi:num,eps:num}", "engine": false}}`
- `nutationObliquity` (typed): input `[3]` expected `{"ok": {"$o": [["dpsi", -0.004618399114635611], ["eps", 0.4084154916819031]]}}` got `{"$throw": {"name": "DECODE", "msg": "type {dpsi:num,eps:num}", "engine": false}}`
- `moonCoords` (typed): input `[18]` expected `{"ok": {"$o": [["ra", 1.6637881447644298], ["dec", 0.36299165696505464], ["dist", 359541.55085606425` got `{"$throw": {"name": "DECODE", "msg": "type {ra:num,dec:num,dist:num,lon:num}", "engine": false}}`
- `moonCoords` (typed): input `[3]` expected `{"ok": {"$o": [["ra", -1.7746354803675457], ["dec", -0.3366132790765672], ["dist", 406414.0168190155` got `{"$throw": {"name": "DECODE", "msg": "type {ra:num,dec:num,dist:num,lon:num}", "engine": false}}`
- `getMoonIllumination` (typed): input `[null]` expected `{"$throw": {"name": "TypeError", "msg": "Cannot read properties of null (reading 'valueOf')", "engin` got `{"$throw": {"name": "DECODE", "msg": "type {fraction:num,phase:num,angle:num,waxing:bool}", "engine"`
- `hoursLater` (translator): input `[[], ""]` expected `"date946684800000"` got `"dateNaN"`
- `hoursLater` (translator): input `[[], 0]` expected `"date946684800000"` got `"dateNaN"`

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
- Decisions logged for this library: 281 (state, scores, decision, outcome) in `e2e/out/suncalc/decisions.jsonl`; also appended to `e2e/training/decisions.jsonl`.
- Policy: simple scored rule `rule-v1`. A learned policy can replace it.
