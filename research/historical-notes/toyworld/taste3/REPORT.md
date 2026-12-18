# taste3: tuning taste rounds (toy world, 2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. Size fixed: V5 reaches 1.021x best (taste2 C2 1.055-1.060). Size line 1.04 met.
2. Cost NOT fixed: every variant that shrinks size costs 9x-16x round-0 checks (V5 14.6x vs line 4x). FAIL.
3. Only V1 (early stop) meets its cost line (3.43x) but loses size (1.066 vs 1.060): FAIL on size.
4. Solve 1000/1000 and wrong 0 for every variant and round (36 files, both core.ts evaluators + numpy). "Can't" 0.
5. No variant passes all its lines.
6. V2 root k=3: 1.031. V3 pair re-split: 1.024 (strongest and most expensive).
7. Wishes at exactly best size: 347 round 0, 719 taste2 C2, 870 V5.
8. V4 targeting (small size predictor) cut cost only slightly (15.6x vs 16.0x).
9. 28 dev settings tried: none had size <= 1.04 AND checks <= 4x.
10. Wish 1070 (stuck at 22 in taste2) now 17 (best 15).

## Dev / final split
Dev = 200 of the 1200 test wishes (index % 6 == 0); settings chosen on dev only; final = the other 1000. Same models, no retraining, same accept rule, correct after every round.

## Final table (1000 wishes, R5; checks / round-0 mean 16.0)
| variant | size/best | depth over d* | checks x r0 | R1 size / checks | accepted R1..R5 | at best size | pass |
|---|---|---|---|---|---|---|---|
| round 0 | 1.194 | 0.09 | 1.00 | - | - | 347 | - |
| V0 = taste2 C2 | 1.060 | 0.07 | 5.04 | 1.066 / 2.87 | 466,36,2,0,0 | 719 | - |
| V1 early stop | 1.066 | 0.07 | 3.43 | 1.066 / 2.87 | 466,0,0,0,0 | 697 | FAIL size |
| V2 root k=3 | 1.031 | 0.04 | 9.22 | 1.032 / 7.13 | 595,7,1,0,0 | 820 | FAIL checks |
| V3 pair top2 x top2 | 1.024 | 0.03 | 16.03 | 1.035 / 8.12 | 570,50,9,4,0 | 861 | FAIL checks |
| V4 targeted + root k=3 + pair | 1.020 | 0.03 | 15.64 | 1.027 / 11.29 | 599,32,5,3,1 | 875 | FAIL checks |
| V5 combo | 1.021 | 0.03 | 14.57 | 1.026 / 12.11 | 605,28,0,0,0 | 870 | FAIL checks |
Solve 1000/1000, wrong 0 in all rows.

## Examples
Wish 1090 (best 15): V0 24 parts; V5 15 `2 + (if y then (y + (if x then (y + 3) else 1)) else (3 + 2))`. Wish 1178 (best 15): V0 22; V5 15. Wish 1070: 36 -> 22 -> 17.

## Why cost fails
The root: forcing 2-3 root splits and solving both children each time is expensive (pair at the root alone 12.6-13.3x on dev). Cheapest config keeping most gain on dev: root k=3 + early stop, no pair: size 1.036, 7.9x.

## Limits
Toy, 7 legal splits, one deterministic run, small dev (dev and final agreed within about 0.01). Dev grid run 3 times as settings were added after seeing dev numbers; V5 pass lines never changed.

## Files and re-run (toyworld/taste3/)
PASS_LINES.md, taste3.py, analyze.py, verify.ts, settings.json, logs, out/. `python taste3.py dev`; `python -I analyze.py dev`; `SHARD=i NSH=4 python taste3.py final` (i=0..3); `NSH=4 python taste3.py merge`; `python -I analyze.py final`; `node verify.ts out V5_R5`.
