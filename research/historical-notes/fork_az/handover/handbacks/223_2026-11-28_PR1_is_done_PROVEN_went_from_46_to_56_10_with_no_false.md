time: 2026-11-28T22:02:39.524Z
source: agent-aedc3a9c61deb5162.jsonl
(helper output, saved verbatim; not owner text)

PR1 is done. PROVEN went from 46 to 56 (+10), with no false proof found. Typed went from 72 to 82. Nothing was edited in e2e, pv4 or cp1, and the Lean kernel was not touched.

## Step 1: where the 135 not-PROVEN functions were lost
Files: `pr1/out/census.csv` (one row per function: stage, reason, evidence) and `pr1/out/buckets.md`.
By stage: typing step 99, prover 26, typed replay 10.

| stage | reason | count | 2 examples |
|---|---|---|---|
| typing | one value has two types (string or array, number or string) | 18 | color-diff rgbaToLab, compare-versions compareStrings |
| typing | type cannot be fixed (any-type input, index of an Option) | 16 | fast-diff diff_compute_, diff_halfMatch_ |
| typing | changes objects or arrays (for-in, member write, splice) | 11 | fast-diff diff_cleanupMerge, jsesc forOwn |
| prover | solver timeout or time limit | 10 | content-type parameterValue, unescapeQuotedPairs |
| typing | uses an outside package (`new Bn`, `new Pipe`) | 10 | leb128 read, readBn |
| typed replay | **no recorded case fits the typed form (fixed)** | 10 | suncalc toDays, ngeohash bboxes_int |
| typing | uses a built-in global (Array, Object, Date, RegExp, Buffer...) | 9 | compare-versions validate, content-type format |
| typing | passes functions around (callbacks) | 9 | jsesc forEach, isObject |
| typing | other JS feature (`new`, `?.`, concat, toString) | 8 | content-type parse, parseParameters |
| typing | regex or string method | 7 | compare-versions validateAndParse, satisfies |
| prover | e2e builds against the old t3 helper library (t4 helpers like s_to_lower are missing) | 6 | jsonpointer untilde, ngeohash decode_bbox |
| typing | calls a function that has no typed form | 5 | color-diff ciede2000, compare-versions compare |
| typing | recursive type | 5 | fast-diff diff_main, diff_bisectSplit_ |
| prover | e2e calls the prover wrong (cuts record types at each ","; runs without the big stack) | 5 | color-diff xyzToLab, normalize |
| prover | prover does not handle this type or method | 3 | compare-versions tryParse, fast-diff make_edit_splice |
| typing | typed Rust differs from node in the last float bit | 1 | color-diff rgbToXyz |
| prover | BOUNDED only | 1 | content-type isTypeValid |
| prover | no reason recorded | 1 | percentile validateInput |

## Step 2: the fix
I picked "no recorded case fits the typed form". The typed Rust was fine. The recorder never passed a real Date to suncalc: 0 of 529 toDays cases is a Date. For getSetJ and bboxes_int, no recorded case has all its arguments as numbers. So replay checked nothing and e2e never called the prover.

What I built, all inside `pr1/`:
- **New recordings:** `tools/record_extra.mjs` runs the real library on inputs that fit the typed form: real Dates, all-number argument lists, edge values. It uses cp1's two-pass pinned method and writes a file locked with a hash, in `pr1/rec/`.
- **Replay:** `tools/judge_extra.mjs` is a copy of t4's judge. All 10 replay clean (283 to 300 cases each, 0 bad). Test of the replay itself: I changed 5 expected outputs on purpose and it caught all 5.
- **Prover:** `pr1/pv4c` is a copy of pv4's code. `tools/prove.py` runs pv4's own big-stack launcher and passes types whole. The prover logic is not changed.

This prover-call fix also repairs the "e2e calls the prover wrong" reason. I measured that separately and wrote it down before the run as a second line in `PASS_LINES.md`.

## Before and after (`pr1/out/after.md`)

| function | before | after | plants |
|---|---|---|---|
| suncalc toDays | UNRESOLVED | PROVEN | 5/5 REFUTED |
| suncalc hoursLater | REFUTED (translator form) | PROVEN (typed form) | 4/4 REFUTED |
| suncalc civilMidnight | UNRESOLVED | PROVEN | 5/5 REFUTED |
| suncalc getPosition | UNRESOLVED | PROVEN | 5/5 REFUTED |
| suncalc getMoonPosition | UNRESOLVED | PROVEN | 3/3 REFUTED |
| suncalc getMoonIllumination | UNRESOLVED | PROVEN | 3/3 REFUTED |
| suncalc moonHourAngle | UNRESOLVED | PROVEN | 4 REFUTED, 1 came out PROVEN but is the same program |
| suncalc moonHeight | UNRESOLVED | PROVEN | 2 REFUTED, 1 UNKNOWN (time limit), 1 came out PROVEN but is the same program |
| color-diff xyzToLab (prover-call fix) | TESTED | PROVEN | 3/3 REFUTED |
| suncalc moonCoords (prover-call fix) | TESTED | PROVEN | 3/3 REFUTED |
| suncalc getSetJ | TESTED | UNKNOWN (does not compile with the old t3 helper library) | none needed |
| ngeohash bboxes_int | TESTED | UNKNOWN (prover cannot read a piece of Rust: the `[` sign) | none needed |
| color-diff normalize, fast-diff remove_empty_tuples | TESTED | UNKNOWN (prover does not handle these types) | none needed |
| fast-diff diff_commonOverlap_ | TESTED | UNKNOWN (time limit) | none needed |

`PASS_LINES.md` expected +8 from this bucket and +2 from the prover-call fix. Both came true.

**Plant check:** 40 planted bugs in total. 37 came out REFUTED and 1 UNKNOWN. The 2 that came out PROVEN are not real bugs. I checked both by reading the code, not with a tool:
- **moonHourAngle:** the plant changed `unwrap_or(NAN)` to `unwrap_or(1.0 + NAN)`. 1 + NaN is still NaN, so nothing changes.
- **moonHeight:** the plant changed `sin` to `cos` inside `azimuth()`. moonHeight never reads the azimuth field, so its result cannot change.

## Things to know
- **moonHeight has the thinnest plant check:** only 2 real bugs caught out of 4 plants. 5 plants did not finish within 900 s.
- **Same trust as the other 46:** these proofs rest on what pv4 trusts but does not check (sin, cos, atan2 and similar; see `pv4/TRUST.md`).
- **The 10 new PROVEN are measured in my copy only.** The official e2e score stays 46 until e2e takes in the extra recordings and the prover-call fix.
- **Easy next win (proposal, not tested):** point e2e's prover build at t4's helper library, for the 6 "does not compile" functions plus getSetJ.

No processes of mine are left running. Everything is in C:\Users\ilver\Desktop\AI\pr1 (86 MB).
