# PR1 pass lines (written BEFORE the fix is built)

Baseline: e2e run11 = 181 functions, 46 PROVEN.

## Chosen bucket: R1 "no recorded case fits the typed domain" (10 functions)
The typed Rust exists and compiles, but the e2e judge skipped ALL recorded cases ("outside typed domain").
Real cause (looked at cp1/rec/suncalc.cases.jsonl): the recorder never passed a real Date to suncalc
(0 of 529 toDays cases is a Date; inputs are strings, numbers, plain objects). getSetJ and bboxes_int:
no recorded case has all 9 / 5 arguments as numbers. So replay n=0 -> e2e never calls the prover.

Functions: suncalc toDays, getPosition, civilMidnight, getMoonPosition, getMoonIllumination, hoursLater,
moonHeight, moonHourAngle, getSetJ; ngeohash bboxes_int.

Fix (copy inside pr1/, no edit of e2e/, pv4/, cp1/):
1. pr1 extra recorder: run the REAL library on typed-domain inputs (real Date objects, all-number argument
   lists, edge values NaN/Inf/-0), same two-pass pinned method as cp1/record.mjs, hash-locked file in pr1/rec/.
2. pr1 judge (copy of t4/gate/judge.mjs) replays the t4 exes on these cases.
3. Prover: copy of pv4 code in pr1/pv4c, called through pv4's own big-stack launcher (big.py), types passed
   whole (not split on ","). Prover logic and Lean kernel untouched.

Expected (PASS line A): +8 PROVEN (toDays, getPosition, civilMidnight, getMoonPosition, getMoonIllumination,
hoursLater, moonHeight, moonHourAngle). Reason: pv4 already proved these 8 on the SAME Rust text
(checked: only harness name differences in 2 files). getSetJ and bboxes_int: expected NOT proven
(getSetJ was never given to pv4; bboxes_int = pv4 "unsupported: rust atom [").
Pass = at least 6 of the 8 move to PROVEN, all replays clean, and every new PROVEN function passes the plant check.
Fail = any planted bug comes out PROVEN on a newly proven function that is not a truly equal mutant (false proof).

## Side line B (same prover call fix, measured separately, not the chosen bucket)
P2 glue: e2e splits record types on "," and runs without the big stack. Functions: xyzToLab, normalize,
remove_empty_tuples, diff_commonOverlap_, moonCoords. Expected +2 PROVEN (xyzToLab, moonCoords: pv4 proved
them on the same text). Others expected UNKNOWN.

Best case total: 46 -> 56. Pass line: 46 -> at least 52 with zero false proofs.
