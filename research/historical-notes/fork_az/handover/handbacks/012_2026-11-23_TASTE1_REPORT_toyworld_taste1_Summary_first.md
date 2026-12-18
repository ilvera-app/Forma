time: 2026-11-23T00:23:44.821Z
source: agent-aeb25c938fd5d3a9d.jsonl
(helper output, saved verbatim; not owner text)

TASTE1 REPORT (toyworld/taste1/). Summary first.

SUMMARY (10 lines)
1. No new variant passed my pass lines. Wrong programs: 0 in all runs (13,342 returned programs, both core.ts evaluators).
2. Best raw variant: T3 (k=2 only when unsure): 97.8% solved (label-A 99.8%), size 1.066x best, checks about 1.6x label-A.
3. T2 (label A + 0.1 x taste loss): 97.4% solved, size 1.095x (misses both lines).
4. T1 (two heads, safe + small): raw 91.9% solved, size 1.049x. It did NOT fix the problem. Hand model T1 (thr 0.95): 94.9%, 1.051x.
5. Plain taste (raw-C) was 91.2% / 1.072x. So T3 and T2 gain 6-7 points over plain taste and keep most of the size gain.
6. k=2 everywhere (reference): raw 99.9%, 1.061x, but 6x the checks (126 vs 20). Still about 50x fewer than the search engine (6,273).
7. Every failure is a visible "can't"; none are wrong.
8. val8 is too easy (shallowest depth only 2-3; label-A 100%). Thresholds picked there were too bold for deep test wishes (T3 margin 2.0 gave 100% on val8, 97.8% on test).
9. Hand model as comparison: T2 and T3 do not help it (T2_0.3 78%, T3 85%); only T1 (95%) and k=2 (98.3%) help.
10. Status: TESTED. Question "taste without losing solve rate" is NOT solved by T1/T2/T3 at these settings.

TABLE (test 10-15 parts, 1200 wishes, 1 try, raw conv model unless said)
| variant (setting chosen on val8) | solved | "can't" | wrong | size/best | depth over d* | median checks (15 parts) |
|---|---|---|---|---|---|---|
| raw-A (reference) | 1198 = 99.8% | 2 | 0 | 1.197 | 0.09 | 20 |
| raw-C (plain taste) | 1094 = 91.2% | 106 | 0 | 1.072 | 0.15 | 17 |
| raw T1 two heads (S thr 0.8) | 1103 = 91.9% | 97 | 0 | 1.049 | 0.18 | 17 |
| raw T2 (A + 0.1 C) | 1169 = 97.4% | 31 | 0 | 1.095 | 0.12 | 18 |
| raw T3 (C model, k=2 if margin<2.0) | 1174 = 97.8% | 26 | 0 | 1.066 | 0.13 | 32 |
| raw-C k=2 all nodes (reference) | 1199 = 99.9% | 1 | 0 | 1.061 | 0.12 | 126 |
| hand-A | 1200 = 100% | 0 | 0 | 1.249 | 0.01 | 21 |
| hand-C | 930 = 77.5% | 270 | 0 | 1.039 | 0.21 | 15 |
| hand T1 (thr 0.95) | 1139 = 94.9% | 61 | 0 | 1.051 | 0.22 | 16 |
| hand T2 (A + 0.3 C) | 936 = 78.0% | 264 | 0 | 1.041 | 0.17 | 15 |
| hand T3 (margin 3.0) | 1021 = 85.1% | 179 | 0 | 1.038 | 0.19 | 25 |
| hand-C k=2 all nodes (reference) | 1179 = 98.3% | 21 | 0 | 1.035 | 0.20 | 120 |

Solve rate by shallowest depth d* (2/3/4/5/6), raw: A 100/100/99.8/99.6/100; C 100/96.5/90.3/87.0/93.0; T1 100/93.8/92.2/89.0/92.2; T2 100/99.1/97.8/95.7/96.1; T3 100/99.6/97.6/96.1/99.2. Per size, raw T3: 99.5/98.5/99.5/97.0/96.5/96.0 (10..15). Raw T2 10..15: 100/99/99/95/97/94.5. T1 loses most at 11, 13, 15 parts (86-92%). Slight dip with size remains: fewer wishes solved at 15 parts than at 10.

PASS / FAIL (PASS_LINES.md, written before the test run, unchanged)
Lines: 0 wrong=0; 1 solve within 1 point of A pooled (raw >=98.8%) and every size within 2 points; 2 size <=1.08 and below A; 3 depth over d* <=0.25; 4 (T3/k=2) median checks <=2.5x A.
- raw T1: line 0 PASS, 1 FAIL (91.9%), 2 PASS, 3 PASS -> FAIL.
- raw T2: 0 PASS, 1 FAIL (97.4%), 2 FAIL (1.095), 3 PASS -> FAIL.
- raw T3: 0 PASS, 1 FAIL (97.8%; size 13 = 97.0% is 3 points under A), 2 PASS (1.066), 3 PASS, 4 PASS (32 vs 20 = 1.6x) -> FAIL on line 1 only.
- raw k=2 all nodes: reference row; size 1.061 and 99.9% solved, but checks 6.3x -> fails line 4 (as expected, not a candidate).
- hand T1, T2, T3: all FAIL line 1 (94.9%, 78.0%, 85.1%).

EXAMPLES (real, test12, raw)
- Wish 1 (d*=3, best 14 parts). label-A gave 16 parts: `y + (if y then (if x then x else 3) else (if x then (3+2) else (3+3)))`. T3 gave 14 (best): `y + (if y then (if x then x else 3) else (3 + (if x then 2 else 3)))` with 24 checks.
- Wish 5 (best 12). A: 14 parts. T3: 12 parts: `if x then (3 + (if y then 1 else 3)) else (if y then y else 1)`.
- Wishes 13 and 31: plain taste raw-C says "can't"; T3 solves both (14 parts; 45 and 29 checks).
- T1 still says "can't" on test12 wishes 5, 31, 33, 128, 149 (all 12-14 best parts). The safe head is not safe enough: its label (children buildable within one extra level) is too loose, and where the Q head is sure, a split with S above 0.8 can still overshoot.

WHAT WAS BUILT / HOW (TESTED)
- New label S (dump_safe.ts): for each of the 30,927 training nodes, splits whose children can all still be built within one level more than the shallowest. Mean 3.26 safe splits per node vs 1.75 label-A splits.
- Two-head net (conv raw / hand): head Q trained on taste labels (shallowest and fewest parts); head S trained with a per-split yes/no loss on S. Pick = best Q among splits with sigmoid(S) > thr; if none, best S.
- T2: loss = A-loss + lambda x C-loss, lambda 0.1 or 0.3.
- T3: the old plain raw-C / hand-C models; proposals k=2 at a node only if (best score - second score) < margin, else k=1. Checks include the extra proposals.
- Val8 sweep (243 wishes): thr 0.2-0.95; lambda 0.1/0.3; margin 0.5-5; rule fixed in taste.py `select` (among settings with val8 solved >= label-A, take the smallest size / fewest checks). Picked: raw T1 0.8, T2 0.1, T3 2.0; hand T1 0.95, T2 0.3, T3 3.0. Settings were not changed after seeing test.
- Training: 6 new models, 8 epochs (raw) / 40 (hand), same data and 10% watch-set as v2. label-A and label-C models are the v2 models, copied (same data, same generator, same test sets).

LIMITS / HONEST NOTES
- val8 is easy (d* 2-3, A = 100%, plain taste already 98.8%), so it could not tell safe thresholds from bold ones. Thresholds/margins chosen there were too bold for deep wishes. From the val8 table I cannot say which setting would do better on test; I did not look at test sweeps to pick (not done, would break the rule). A stricter val set with deep wishes would be a new, separate test.
- Single training run per model (seed 0); small differences (e.g. T1 91.9 vs C 91.2) are within noise. T2 vs T3 (97.4 vs 97.8) is also within noise.
- Hand-model T2/T3 comparison: same pattern as v2: its taste model is much more overconfident.
- Model still gets help (split rules compute child wishes), as in v2. No GPU/network used. CPU total ~65 min (training 36 min in parallel; test ~20 min).
- verify.ts here reads results_<which>.json; used as `node verify.ts data_k2 test_raw` and `test_hand`.

PROPOSAL (NOT TESTED)
- Train S with a stricter safe label (children buildable within the SAME shallowest depth, i.e. label A) or on deeper nodes (training only has d* 1-3; test goes to 7).
- T3 with the margin taken from the S head instead of Q, and a margin sweep on a deep val set; k=2 only at the top 3 levels (the plain-taste errors were mostly there, per v2 analysis).
- More epochs for raw (loss was still falling at epoch 8).

FILES (C:\Users\ilver\Desktop\AI\toyworld\taste1\)
PASS_LINES.md, taste.py (train/run/select), dump_safe.ts (S labels, adds posS to data_k2/train.json), report.py (tables), verify.ts, world.ts, logs (log_train_*, log_val_*, log_test_*), data_k2/ (lib, train, tests, models model_{raw,hand}_{A,C,T1,T2_0.1,T2_0.3}.npz, results_val_*.json, results_test_*.json, selected_*.json). splitter_v2 was not edited.

RE-RUN (use %LOCALAPPDATA%\Programs\Python\Python312\python.exe as python; from taste1/)
1. `node --max-old-space-size=12000 dump_safe.ts` (40 s; data_k2/train.json must be the one from splitter_v2, with posA/posC; run once only)
2. `python taste.py train data_k2 raw T1` (also raw T2_0.1, raw T2_0.3, hand T1, hand T2_0.1, hand T2_0.3; raw ~35 min each when run 6 at once)
3. `set KINDS=raw` then `python taste.py run data_k2 val`, then `python taste.py select data_k2 x` (same for KINDS=hand)
4. `set KINDS=raw` then `python taste.py run data_k2 test` (KINDS=hand too), then `node verify.ts data_k2 test_raw` and `test_hand`, then `python report.py`.
