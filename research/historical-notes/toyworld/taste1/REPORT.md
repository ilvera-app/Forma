# taste1: taste without losing solve rate? (toy world, 2026-11-23)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. No new variant passed the pass lines. Wrong programs 0 in all runs (13,342 returned, both core.ts evaluators).
2. Best raw: T3 (k=2 only when unsure) 97.8% solved (label-A 99.8%), size 1.066x best, checks about 1.6x label-A.
3. T2 (label A + 0.1 x taste loss): 97.4%, size 1.095x (misses both lines).
4. T1 (two heads, safe + small): raw 91.9%, 1.049x: did NOT fix it. Hand T1 (thr 0.95): 94.9%, 1.051x.
5. Plain taste raw-C 91.2% / 1.072x: T3 and T2 gain 6-7 points and keep most of the size gain.
6. k=2 everywhere (reference): raw 99.9%, 1.061x, 6x the checks (126 vs 20); still about 50x fewer than search (6,273).
7. Every failure is a visible "can't"; none wrong.
8. val8 too easy (d* 2-3; label-A 100%): thresholds picked there were too bold for deep test wishes.
9. Hand model: T2/T3 do not help it (78%, 85%); only T1 (95%) and k=2 (98.3%).
10. "Taste without losing solve rate" NOT solved by T1/T2/T3 at these settings.

## Table (test 10-15 parts, 1200 wishes, 1 try, raw conv unless said)
| variant | solved | "can't" | wrong | size/best | depth over d* | median checks (15 parts) |
|---|---|---|---|---|---|---|
| raw-A (reference) | 99.8% | 2 | 0 | 1.197 | 0.09 | 20 |
| raw-C (plain taste) | 91.2% | 106 | 0 | 1.072 | 0.15 | 17 |
| raw T1 two heads (thr 0.8) | 91.9% | 97 | 0 | 1.049 | 0.18 | 17 |
| raw T2 (A + 0.1 C) | 97.4% | 31 | 0 | 1.095 | 0.12 | 18 |
| raw T3 (C, k=2 if margin<2.0) | 97.8% | 26 | 0 | 1.066 | 0.13 | 32 |
| raw-C k=2 all (reference) | 99.9% | 1 | 0 | 1.061 | 0.12 | 126 |
| hand-A | 100% | 0 | 0 | 1.249 | 0.01 | 21 |
| hand-C | 77.5% | 270 | 0 | 1.039 | 0.21 | 15 |
| hand T1 (0.95) | 94.9% | 61 | 0 | 1.051 | 0.22 | 16 |
| hand T2 (A + 0.3 C) | 78.0% | 264 | 0 | 1.041 | 0.17 | 15 |
| hand T3 (margin 3.0) | 85.1% | 179 | 0 | 1.038 | 0.19 | 25 |
| hand-C k=2 all (reference) | 98.3% | 21 | 0 | 1.035 | 0.20 | 120 |
By d* (2/3/4/5/6), raw: A 100/100/99.8/99.6/100; C 100/96.5/90.3/87.0/93.0; T1 100/93.8/92.2/89.0/92.2; T2 100/99.1/97.8/95.7/96.1; T3 100/99.6/97.6/96.1/99.2. Raw T3 by size 10..15: 99.5/98.5/99.5/97.0/96.5/96.0 (slight dip with size).

## Pass lines (written before the test run)
0 wrong; 1 solve within 1 point of A pooled and every size within 2; 2 size <= 1.08 and below A; 3 depth over d* <= 0.25; 4 (T3/k=2) median checks <= 2.5x A.
raw T1 FAIL (line 1). raw T2 FAIL (lines 1, 2). raw T3 FAIL on line 1 only (97.8%; size 13 is 3 points under A). k=2-all fails line 4 (reference). hand T1/T2/T3 FAIL line 1.

## Examples (test12, raw)
- Wish 1 (best 14): label-A 16 parts `y + (if y then (if x then x else 3) else (if x then (3+2) else (3+3)))`; T3 14 parts `y + (if y then (if x then x else 3) else (3 + (if x then 2 else 3)))`, 24 checks.
- Wish 5 (best 12): A 14 parts; T3 12 `if x then (3 + (if y then 1 else 3)) else (if y then y else 1)`.
- Wishes 13, 31: raw-C "can't"; T3 solves both.
- T1 still "can't" on wishes 5, 31, 33, 128, 149: its safe label (children buildable within one extra level) is too loose.

## How (TESTED)
Label S (dump_safe.ts): splits whose children can all be built within one level more than the shallowest (mean 3.26 safe splits per node vs 1.75 label-A). Two-head net: Q on taste, S yes/no per split; pick best Q among sigmoid(S) > thr. T2: A-loss + lambda C-loss. T3: plain C models, k=2 when best - second score < margin. Val8 sweep with a fixed select rule; settings not changed after seeing test.

## Limits
val8 easy -> thresholds too bold for deep wishes; a deep val set would be a separate test. One training run per model (T1 vs C and T2 vs T3 differences within noise). Model still helped by split rules computing child wishes. CPU about 65 min.

## Proposals (not tested)
Stricter safe label (label A) or training on deeper nodes; T3 margin from the S head; k=2 only at the top 3 levels; more epochs.

## Files and re-run (toyworld/taste1/)
PASS_LINES.md, taste.py, dump_safe.ts, report.py, verify.ts, world.ts, logs, data_k2/. Re-run: dump_safe.ts once; `python taste.py train data_k2 raw T1` (etc.); `python taste.py run data_k2 val`; `python taste.py select data_k2 x`; `python taste.py run data_k2 test`; `node verify.ts data_k2 test_raw` / `test_hand`; `python report.py`.
