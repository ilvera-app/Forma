# E2E run12 (PR2): PR1 fixes merged into e2e

One command, as before: `bash e2e/migrate.sh all` (log e2e/run12.log; full table e2e/SUMMARY.md).
Changed in e2e (backups `*_before_pr2.*`, old outputs in e2e/out_before_pr2/):
1. Extra typed-domain recordings e2e/rec_extra (from pr1/rec, real library, hash-locked). Lock = recording sha256 + library source sha.
   e2e/js/judge_extra.mjs replays them; results are ADDED to the t4 judge results. Edited-file test: lock false, 0 cases used.
2. Prover call: e2e/pv_glue.py runs pv4/rust_p2.py (file unchanged) with big stack, types as a JSON list, test exe built
   against the t4 helper library (e2e/runtime/rt4 = same rtlib.rs the crates use). New cache key (p2g_); old PROVEN reused
   only for same text and no ',' in types.

## Before / after (run11 -> run12)
| library | typed | proven | gate pass | refuted |
|---|---|---|---|---|
| color-diff | 7 -> 7 | 5 -> 6 | 4 -> 4 | 2 -> 2 |
| ngeohash | 9 -> 10 | 3 -> 3 | 9 -> 10 | 1 -> 1 |
| suncalc | 14 -> 23 | 12 -> 21 | 11 -> 19 | 1 -> 0 |
| other 17 libraries | same | same | same | same |
| TOTAL (181) | 72 -> 82 | 46 -> 56 | 101 -> 110 | 8 -> 7 |

All 20 crates build; crate tests 0 fail (same as run11).

## Newly PROVEN (10), each plant-checked (pv4 plant method, 5 plants, via e2e/pv_glue.py)
| function | replay n / bad | plants |
|---|---|---|
| suncalc toDays | 300 / 0 | 5 REFUTED |
| suncalc hoursLater | 300 / 0 | 4 REFUTED (only 4 plants possible) |
| suncalc civilMidnight | 300 / 0 | 5 REFUTED |
| suncalc moonHourAngle | 300 / 0 | 4 REFUTED, 1 PROVEN = same program |
| suncalc getPosition | 300 / 0 | 5 REFUTED |
| suncalc getMoonPosition | 300 / 0 | 5 REFUTED |
| suncalc getMoonIllumination | 299 / 0 | 5 REFUTED |
| suncalc moonCoords | 483 / 0 | 4 REFUTED, 1 UNKNOWN |
| color-diff xyzToLab | 40 / 0 | 5 REFUTED |
| suncalc moonHeight | 300 / 0 | 3 REFUTED, 1 UNKNOWN, 1 PROVEN = same program |

49 plants: 45 REFUTED, 2 UNKNOWN, 2 PROVEN. Both PROVEN plants are the same program (checked by reading the text):
- moonHourAngle: `unwrap_or(f64::NAN)` -> `unwrap_or(1.0 + f64::NAN)`; 1 + NaN is NaN.
- moonHeight: `js_sin(h)` -> `js_cos(h)` inside `azimuth()`; moonHeight only reads `altitude` and `distance`, never `azimuth`.
False proofs: 0. Plant logs: pr2/out/plant_*.log, pr2/out/plant_run12.txt.

## Other changes (honest)
- content-type isTypeValid: BOUNDED -> UNKNOWN ("solver: timeout on 1 of 38 goals"). Not a PROVEN loss; solver time.
- ngeohash bboxes_int: now typed clean (283/0) but not tried by the prover (per-library time budget used up).
- suncalc getSetJ: typed clean (298/0), prover UNKNOWN (time limit; also with callee summaries at 300 s).
- P1 bucket (t4 helper library): the 6 functions now COMPILE, but none is proven: untilde (closure), ngeohash decode/decode_bbox
  (Rust parse of the dict table), querystringify decode/encode (type Nul<str>), range-parser parse (record-with-Vec return).

## Step 4 slice: run13 (same command), Rust enum for "one value with two types"
t4 already prints Uni<num|str> as a Rust enum; the prover now models it (e2e/pv_uni.py: `Num(x)` = JS number x, `Str(s)` = JS string s,
return types only) and js_parse_int as the same unknown function as JS parseInt (ASSUMED; checked vs node on 111,226 strings, 0 mismatches).
Cache: an "unsupported" UNKNOWN from an older glue version is tried again.
| | run12 | run13 |
|---|---|---|
| PROVEN | 56 | 57 (+ compare-versions tryParse) |
| typed | 82 | 82 |
| other changes | - | none |
tryParse plants: auto 3 (1 REFUTED, 2 UNKNOWN; one UNKNOWN is radix 10 -> 10.5, the same program since radix is cut to an integer);
hand plants on the enum (swap branches, empty string, number-as-string): 3 REFUTED. False proofs: 0.
Table: e2e/SUMMARY_run13_table.md (= SUMMARY.md now).
