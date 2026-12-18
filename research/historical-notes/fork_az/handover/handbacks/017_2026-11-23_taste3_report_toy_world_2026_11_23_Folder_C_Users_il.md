time: 2026-11-23T00:47:36.924Z
source: agent-a0b873f072458a5e4.jsonl
(helper output, saved verbatim; not owner text)

# taste3 report (toy world, 2026-11-23). Folder: C:\Users\ilver\Desktop\AI\toyworld\taste3\ (taste2 untouched; I could write files, so this is also in the logs there, but no REPORT.md written)

## Summary (10 lines)
1. Size is now fixed. V5 reaches 1.021x best (taste2 C2 was 1.055-1.060). Pass line 1.04 met.
2. Cost is NOT fixed. Every variant that shrinks size costs 9x-16x the checks of round 0. V5 14.6x vs line 4x. FAIL.
3. Only V1 (early stop) meets its cost line (3.43x), but it loses size (1.066 vs 1.060): FAIL on size.
4. Solve 1000/1000 and wrong 0 for every variant and every round (36 result files, both core.ts evaluators via verify.ts, plus numpy). "Can't" 0.
5. No variant passes all its lines. V2, V3, V4, V5 pass size, fail checks. V1 passes checks, fails size.
6. Size from V2 root k=3: 1.031. From V3 pair re-split: 1.024. Pair is the strongest knob and also the most expensive.
7. Wishes at exactly best size: 347 at round 0, 719 for taste2 C2 (V0), 870 for V5.
8. V4 targeting (a small size predictor) cut cost only about 2 to 3 checks-points of 16 at same size (V4 15.6x vs V3 16.0x). It did not make things cheap.
9. On dev I tried 28 settings; none had size <= 1.04 AND checks <= 4x. So the V5 line was not reachable with these ideas. I did not change the pass lines.
10. Wish 1070 (stuck at 22 in taste2) now 17 (best 15).

## Dev / final split (TESTED)
Dev = 200 of the 1200 test wishes (index ti % 6 == 0). All settings (gate size, which combo) chosen on dev only. Final numbers = the other 1000 wishes. Same models (raw-A round 0, raw-C taste), no retraining. Same accept rule. Program correct after every round.

## Final table (1000 wishes, last round R5; checks = total / round-0 mean of 16.0)
| variant | size/best | depth over d* | checks x r0 | R1 size / checks | accepted R1,R2,R3,R4,R5 | at best size | pass |
|---|---|---|---|---|---|---|---|
| round 0 | 1.194 | 0.09 | 1.00 | - | - | 347 | - |
| V0 = taste2 C2 (reference) | 1.060 | 0.07 | 5.04 (R3 4.69) | 1.066 / 2.87 | 466,36,2,0,0 | 719 | - |
| V1 early stop | 1.066 | 0.07 | 3.43 | 1.066 / 2.87 | 466,0,0,0,0 | 697 | FAIL size (line: within 0.003 of V0) |
| V2 root k=3 | 1.031 | 0.04 | 9.22 | 1.032 / 7.13 | 595,7,1,0,0 | 820 | FAIL checks (line 4x) |
| V3 pair top2 x top2 | 1.024 | 0.03 | 16.03 | 1.035 / 8.12 | 570,50,9,4,0 | 861 | FAIL checks (line 5x) |
| V4 targeted (gate 1.15 x predicted) + root k=3 + pair | 1.020 | 0.03 | 15.64 | 1.027 / 11.29 | 599,32,5,3,1 | 875 | FAIL checks (line 3.5x) |
| V5 combo | 1.021 | 0.03 | 14.57 | 1.026 / 12.11 | 605,28,0,0,0 | 870 | FAIL checks (line 4x); size and depth ok |
Solve 1000/1000 and wrong 0 in all rows. V5 vs V0: smaller on 179 wishes, larger on 6 (early stop and gate skip some proposals V0 would have made).

## Variants as built (TESTED)
- V1: stop a wish when a round accepts nothing. Round 2 accepts something in only about 36 of 1000 wishes, so stopping loses those: size 1.060 to 1.066, but cost 5.04x to 3.43x.
- V2: at the root, also force the taste model's 2nd and 3rd root splits (children solved by the same taste k=1 then k=2), keep the smallest that builds exactly, plus the normal proposal.
- V3: at each target subtree also try top-2 root splits, and for each child top-2 splits (best per child), grandchildren by taste k=1/k=2. Smallest exact one wins vs normal proposal.
- V4: size predictor = ridge regression on 6 simple features of the wish (cared cells, distinct values, rows/columns that vary, zeros), trained on 840 dev subtrees (label: size after taste proposal; rmse 0.33 in log size). Extra proposals (root k=3 + pair) only if current size > 1.15 x predicted (gate chosen on dev from 1.0/1.15/1.3/1.5; rule: cheapest within 0.005 of the best size).
- V5 (dev rule: pass-line set with fewest checks, else smallest size): nothing on dev met both lines, so it took the smallest size: gate 0.9 x predicted, base proposal ALSO gated, root k=3, pair, early stop.
- Checks count every proposal, every leaf check and every exact build check, as in taste2.

## Examples (final set)
- Wish 1090 (best 15): V0 24 parts `y + (if x then (if y then (y + (3 + 2)) else (3 + (3 + 1))) else (if y then 3 else (3 + (3 + 1))))`; V5 15 parts `2 + (if y then (y + (if x then (y + 3) else 1)) else (3 + 2))`.
- Wish 1178 (best 15): V0 22; V5 15 `if x then (3 + (x + (x + (if y then 1 else x)))) else (y + 2)`.
- Wish 1070 (best 15): round 0 36; V0 22; V5 17.

## Why the cost line fails (honest reading)
The big cost is the root: forcing 2-3 root splits and solving both children each time costs many checks (pair at the root alone, with early stop: 12.6x-13.3x on dev; pair at every level: 14-16x). The gate removes some work but the root is nearly always far above the prediction, so it stays on. Cheapest config that kept most of the gain on dev: root k=3 + early stop, no pair, size 1.036, 7.9x. Nothing under 4x except V1 (and V0 through R2). Not tested: cheaper child solvers (k=1 only), a better predictor (the predictor is weak: it did not separate root from others), restricting pair to subtrees where round 1 left them large.

## TESTED vs PROPOSAL
TESTED: all numbers above. PROPOSAL (not run): use V1 early stop with V2 root k=2 only; learn which wishes need extras from the round-0 program shape; make the pair cheaper by solving grandchildren with k=1 only.

## Limits
Toy world, 7 legal splits. One deterministic run. Dev (200) is small; the dev and final sizes agreed within about 0.01 (V5 dev 1.023 vs final 1.021; V1 dev 1.064 vs final 1.066), so choices held. Predictor trained on dev with V0 outcomes only. "Best" from the exact oracle in the toy. Pass lines for V1-V4 were my own guesses written before any run (PASS_LINES.md).

## Files (C:\Users\ilver\Desktop\AI\toyworld\taste3\)
PASS_LINES.md, taste3.py, analyze.py, verify.ts, settings.json (the dev-chosen final settings), log_analyze_dev.txt (all 28 dev settings), log_analyze_final.txt, log_verify.txt (36 lines, all wrong 0), log_final0-3.txt, log_dev.txt, out/ (dev_*, results_{V0..V5}_R{0..5}.json, dev_pred.json, dev_cfgs.json). Note: dev grid was run 3 times as I added settings (basegate, pair-root only) after seeing dev numbers; the V5 pass lines were never changed.

## Re-run (PowerShell/bash, python = %LOCALAPPDATA%\Programs\Python\Python312\python.exe)
`python taste3.py dev` (about 2 min); `python -I analyze.py dev` (writes settings.json); then 4 processes `SHARD=i NSH=4 python taste3.py final` for i=0..3 (about 5 min); `NSH=4 python taste3.py merge`; `python -I analyze.py final`; `node verify.ts out V5_R5` (each of V0..V5, R0..R5).

