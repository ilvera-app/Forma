# split1: first learned splitter on core set v1 (2026-11-23)
(Written by a helper agent; saved by the main session.)

## Summary
1. toyworld/split1/: tiny model (274k parameters, jax CPU, 10 min training) + top-down generator using core1's split rules and kernel checks.
2. Model alone on held-out data1 test wishes: top-1 idea 82.5% (true tables), 80.8% (derived child wishes); top-4 98.3% / 97.3%.
3. Judged v1 on core1's 180 hidden programs: built 81.1%, right 80.6%, WRONG 0.6%, can't 18.9%. Enumerator Q3 on the same: built 71.7%, wrong 0.6%, can't 28.3%.
4. Can't by size (3-5 / 6-8 / 9-12): 11.7 / 16.7 / 28.3% vs enumerator 3.3 / 28.3 / 53.3%: learned better on mid and big, worse on small by 8 points.
5. v1 on data1 test (sizes 26-40, 90 programs): built only 15.6% (wrong 1/14): FAR below the 50% line (L5 FAIL).
6. 0 own-wish failures in every run; every split kernel-checked.
7. Pass lines (unchanged) v1: PASS L1, L3, L4, L6, L8, L9, L10; FAIL L2 (18.9% vs 14%), L5 (15.6% vs 50%), L7 (flat with size).
8. "Can't" mostly the 20 s time cap per round (28 of 34 on the 180; 53 of 76 on test), with only about 100-400 checks: the generator is slow per check (bank building, look-ahead).
9. Extra v2 AFTER judging (BANKMATCH: a bank piece of up to 3-4 nodes meeting the whole wish ends the branch): 180: can't 11.7%, wrong-of-built 1.3% (2/159); test built 22.2%.
10. Learned part = idea choice + a size head as look-ahead. Forward-only children and siblings of binary ideas come from a HAND-BUILT bank, not the model (a hand rule to replace).

## Built
- enc.ts: wish encoding (typed scope, result type, up to 16 rows: first 12 + last 4). Numbers: flags (finite, NaN, +-Inf, -0, sign, integer), log size, tanh(v/4), fraction, odd, 0.5. Strings: UTF-16 unit features. Lists: length + first/last summaries, all-equal, sorted. Records: field summaries. Cell kind per row (exact / don't care / condition / record with holes). HAND relation features output vs scope variables (equal, lt/gt, difference, -x, 2x, prefix, suffix, includes, length equal). Row size 399.
- dump.ts: 202k train samples (A = true tables of non-leaf nodes; B = derived child wishes with don't-cares/conditions); 4.7k test.
- model.ts, train.py: row MLP 399->192->192, mean+max pool, 31 idea logits + log-size output; class-weighted CE + 0.2 size error; forward pass re-implemented in TS.
- gen.ts: leaves by exact match; model ranks ideas (type-masked), k = 1, 2, 4 with backtracking; siblings/conditions from a bank of up to 3-4 node pieces; look-ahead by predicted child size; forward-only ideas (mod, sindex, fold) from bank search; `if` condition from the bank; visible can't reasons; every derived child through core1 composeCheck; own checkJoint for two or more derived children.
- run.ts: Q3-style wish (16 rows from core1_fix q1Edges + random), up to 3 counter-examples per round from a 4,000 pool, max 10 rounds; judge = 2,000 random + independent edge set; re-run on own rows with evaluators A and B.

## Results v1
(b) core1's 180 hidden programs, seed 2:
| size | built | right | WRONG | can't | wrong of built | checks med/mean | ms med/mean |
|---|---|---|---|---|---|---|---|
| 3-5 | 88.3% | 88.3% | 0 | 11.7% | 0/53 | 2 / 63 | 90 / 2251 |
| 6-8 | 83.3% | 83.3% | 0 | 16.7% | 0/50 | 3 / 85 | 139 / 4339 |
| 9-12 | 71.7% | 70.0% | 1.7% | 28.3% | 1/43 | 9 / 131 | 315 / 6259 |
| ALL | 81.1% | 80.6% | 0.6% | 18.9% | 0.7% (1/146) | 3 / 93 | 154 / 4283 |
| enumerator Q3 | 71.7% | 71.1% | 0.6% | 28.3% | 0.8% (1/129) | cands med 35k | 1052 med |
Head to head: both built 112; only enumerator 17; only learned 34.
(a) data1 test, 90 of 653 programs (every 7th): 26-30 built 16.3%; 31-35 14.8%; 36-40 14.3%; ALL 15.6% (wrong 1/14); runs hit the time cap.
v2 (post-hoc): 180 hidden built 88.3%, wrong-of-built 1.3% (small 96.7% built, 0 wrong); test 22.2% built.

## Failures by hand
- Wrong: all intent loss on rare inputs (control characters "\u0000"), same as the enumerator's; core1_fix2's Q4/Q5 questions not used here.
- Can't (180, v1): list/record literal roots 7 of 68; lget 4/13; map 4/15; eq 4/7; fold 2/3; lcat 2/19; sat 2/3; others single. Forward-only parts not in the small bank have no wish (only bank search). `lget(l,10,llen(l))` used all 1,500 checks.
- Test (a): 28 of 40 lcat-root and 19 of 20 if-root programs fail: `if` needs its condition from the bank (hidden conditions often big folds); lcat of two unknown big parts has no inverse (only a fixed split point); symbolic children concretised to one witness value can destroy the shape. Depth reached 15 on average.
- By child kind: symbolic (floor, lt, sat, slice) and forward-only (fold, mod, sindex, map/filter list side) break most; exact children mostly work.

## TESTED vs PROPOSAL
TESTED: all above (model accuracy, v1/v2 runs; enumerator numbers read from core1_fix results, not re-run).
PROPOSAL: bigger time cap (a 60 s run was killed unfinished); learned sibling/condition scorer; wishes for forward-only parts; split-point model for lcat; control-character edges.

## Limits
Test (a) is a 90-program subset; v2 not judged against pass lines and done after seeing v1. Level-by-level implemented as depth-first recursion (same decisions at k=1). `let` never proposed. Bank is hand-built; size head trained without negatives. Conditions turned into one witness value. Model sees only 16 rows. Wall-clock caps on a shared PC. Hidden program's constants shape the Q3 edge rows (as in core1_fix).

## Files and re-run (toyworld/split1/)
PASS_LINES.md, enc.ts, dump.ts, train.py, model.ts, gen.ts, run.ts, summarize.ts, run_final.sh, run_v2.sh, model.json, feat/ (1.3 GB, rebuildable), results/.
Features: `node dump.ts <shard> feat/<shard>`; `python train.py 10 192`; `sh run_final.sh` (MS=20000 BUDGET=1500, about 13 min, 6 processes); `sh run_v2.sh`; `node summarize.ts final hid|test`.
