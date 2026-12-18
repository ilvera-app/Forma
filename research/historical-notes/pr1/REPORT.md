# PR1 (paused, interim): why 135 functions are not PROVEN, first fix
Saved by main from the helper's hand-back. Resume notes: pr1/out/RESUME.md. Census: pr1/out/census.csv, pr1/out/buckets.md.
Lost at: typing step 99, prover 26, typed replay 10.
Biggest typing buckets: value with two types 18, type cannot be fixed 16, changes objects/arrays 11, outside package 10, built-in globals 9, callbacks 9, other JS features 8, regex/string 7.
Prover buckets: timeout 10, old t3 helper lib 6, e2e calls prover wrong 5, unsupported type/method 3.
Fix done (in pr1 copies only): new recordings that fit typed forms (real Dates, all-number args) + correct prover call.
PROVEN in prover runs: 46 -> 56. Plant-checked safe so far: 5 (toDays, hoursLater, civilMidnight, getPosition, moonHourAngle). Count now 51; 5 more pending plant check.
moonHourAngle plant 1+NaN came out PROVEN: same program (NaN), not a false proof (checked by reading).

## Final (after resume)
PROVEN 46 -> 56 (+10) in pr1 copy; all 10 plant-checked. 40 plants: 37 REFUTED, 1 UNKNOWN, 2 PROVEN that are the same program (1+NaN; azimuth field unread by moonHeight), checked by reading. No false proof.
Official e2e score stays 46 until e2e takes the extra recordings and the prover-call fix.
Next easy win (proposal): prover build against t4 helper library (6 + getSetJ).
