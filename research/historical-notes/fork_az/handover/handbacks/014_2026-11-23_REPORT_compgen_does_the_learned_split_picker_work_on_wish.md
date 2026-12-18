time: 2026-11-23T00:28:40.193Z
source: agent-abd529260866b99f8.jsonl
(helper output, saved verbatim; not owner text)

REPORT: compgen (does the learned split picker work on wish kinds it never saw?)

SUMMARY (10 lines)
1. Answer in this toy: YES for 3 of 4 shifts, no real gap. The raw conv model passes all 4 shifts (limit 10 points; gap 0.0 at 300 checks on every shift).
2. Wrong programs: 0 of 22,600 returned programs (python evaluator and both core.ts evaluators). Visible "can't": 72, all explained below.
3. Raw model, widening to 300 checks: S1 100/100, S2 100/100, S3 100/100, S4 100/100 (shifted / control, %).
4. Raw model, pure k=1: shifted 99.4 / 99.4 / 98.9 / 100, control 99.4 / 100 / 99.7 / 99.7. Gaps are 0.8 points or less.
5. Hand-feature model: S1, S2, S4 are 100% everywhere. S3 is the one real failure: k=1 86.4% vs 100% control (gap 13.6), widening 98.1% (7 "can't").
6. Why hand S3 fails: it never saw "add 2" or "add 3" as a good split (8 of 4,364 training nodes). It picked "add 1" over and over (2,512 slips), ran out of depth and ended in a visible "can't". The raw model does not have this problem.
7. Pass lines (written before the final run, unchanged): W0 PASS, G1 PASS (4 of 4 shifts, raw). Hand model also 4 of 4 at 300 checks.
8. This does NOT show the ExeDec 2-4x gap. The shifts here are weak (see limits). Do not read it as "generalises to anything".
9. The old splitter_v2 models (trained on everything) score 99.7-100% on all shifted sets: the shifted wishes were never hard for it.
10. Total CPU about 70 min, over the 60 min target, because 8 trainings ran at once and the raw ones were slow.

SHIFTS (decided before training; PASS_LINES.md written before the final run)
- S1: train roots have no `if` with x and y together in a branch. Test = wishes whose smallest program has one.
- S2: train only on nodes with shallowest depth d* <= 2. Test = wishes with d* >= 4. This is stricter than the asked "<=3 / 5-7".
- S3: train roots use only constants 0..1. Test = smallest program has at least 3 constants of value 2 or 3, and at least half of its constants are 2 or 3.
- S4: normal training set. Test = behaviours of random programs from another generator (80% `if` with a compound condition, 20% `add`), smallest size 10-15.
- Control for every shift: the same trained model on unshifted wishes of the same sizes. For S4 the control is a random normal sample of 10-15 parts.
- Test sets are 360 wishes (60 per size 10-15). S2c has 314 because few d* <= 3 wishes exist at 15 parts.

TABLE (solved %, median checks of solved; k=1 means one proposal, never retry; w300 means widening, stop at 300 checks)
| shift | model | shifted k=1 | control k=1 | shifted w300 | control w300 | median checks shifted/control | gap w300 |
|---|---|---|---|---|---|---|---|
| S1 | raw | 99.4 | 99.4 | 100 | 100 | 15/15 | 0.0 |
| S1 | hand | 100 | 100 | 100 | 100 | 15/16 | 0.0 |
| S2 | raw | 99.4 | 100 | 100 | 100 | 16/13 | 0.0 |
| S2 | hand | 100 | 100 | 100 | 100 | 16/13 | 0.0 |
| S3 | raw | 98.9 | 99.7 | 100 | 100 | 22/15 | 0.0 |
| S3 | hand | 86.4 | 100 | 98.1 | 100 | 33/14 | 1.9 (k=1 gap 13.6) |
| S4 | raw | 100 | 99.7 | 100 | 100 | 14/15 | 0.0 |
| S4 | hand | 100 | 100 | 100 | 100 | 15/16 | 0.0 |
- Wrong = 0 in every row. "Can't" total over all rows = 72. Raw: 4 at k=1 on S3, about 2 elsewhere, all solved when widened. Hand S3: 7 at 300 checks.
- By depth d*, raw w300: every depth is 100% on every shifted set (S2: d*=4/5/6/7 = 224/224, 93/93, 42/42, 1/1).
- The old splitter_v2 raw-A and hand-A, tested on all shifted sets, are at 99.7-100% k=1 and 100% w300 on every one.
- Training sizes: BASE 30,927 nodes, S1 29,007, S2 25,728, S3 only 4,364 (14%).

REAL FAILURES, looked at by hand (analyze.ts, exact oracle; log_analyze.txt)
1. Raw failures at k=1 are the same kind as in-distribution ones.
   - Example: a 14-part wish that is a chain of `2+3+3+3+if...` with d*=5. At the root the node has x=0 rows of 15 and x>0 rows of 11.
   - The model took "add y" (not a good split); the good picks were "add 3" or "if x". The children kept 15 distinct values, nothing could build them, and the result was a visible "can't".
   - The ID control has the same failure (BASE-raw ID wish #275), and S1c and S2 each have one more of the same shape, so it is not caused by the shift.
   - Other raw misses: "add 3" picked where "add x / add y / if y" was needed, on nodes with only x>0 cells set.
2. Slip rate for raw is about 1-3% per pick on all sets. It is 10% on S3 (329 of 3,311 picks, mostly `if x` / `if y` that keep depth but are not the shallowest), caused by the small, under-trained S3 model (top-1 only 0.88 on its training nodes). These slips were rarely fatal (4 failed wishes of 360), and widening recovers them all.
3. Hand S3 (the one real collapse): 48% of picks were slips, 2,512 of them "add 1".
   - A model fed hand features has one weight per piece. A piece that was never a good split in training ("add 2", "add 3") gets a very low score, so it takes "add 1" and repeats it.
   - The raw conv model scores a split from what the child wish looks like, not from the piece's name, so it transfers.
   - This is the clearest "never saw this kind" failure found. It is not a failure of the raw picker.

PASS / FAIL (pass lines unchanged)
- W0 wrong = 0: PASS.
- G1 raw, w300, within 10 points on at least 3 of 4 shifts, each with 200+ test wishes: PASS (4 of 4, gap 0.0).
- G2 (info) raw k=1: all gaps 0.8 points or less. Hand: S3 is 13.6, the rest 0.
- G3 (info) hand w300: 4 of 4. Old models on shifted sets: no loss.
- G4 (info) median checks: S3 raw 22 vs 15 (1.5x), S3 hand 33 vs 14 (2.4x); others about equal.

TESTED vs PROPOSAL
- TESTED: everything above. All numbers come from scripts. I checked the failed wishes and the slip breakdown by hand through the oracle.
- PROPOSAL (not tested): to see an ExeDec-sized gap, make shifts on what the picker actually sees (child wish values and splits, not program syntax). Use a bigger library, so more than 7 legal splits per node. Re-test with S3-style pieces that never appear as positives and with a harder S4.

LIMITS (plain)
- The picker reads child wishes (values), not program syntax. Shifts defined on the smallest program (S1, S3, S4) change the wish distribution only weakly.
- Labels come from the exact oracle over the whole library, not from the program. So S1/S3 training nodes still show pieces 2 and 3 as good splits (S3 training had 8 such nodes, S1 had no filter on child nodes). Child nodes are tagged by their root, so they are "clean", but their behaviours can be built by x+y-in-branch programs.
- S2: after the first split, every deeper node is a depth the model has seen (<=2). Only the top 1-2 picks of a d* >= 4 wish are new. So depth transfer mostly comes from the recursion.
- S4 is a mild shift: smallest programs have 1.58 `if` on average (vs 1.93 for normal wishes), and the d* spread is similar. 57,379 of 61,351 random programs were rejected because their smallest size was under 10.
- S3 training is only 14% of the data and 8 epochs, so the raw S3 model is under-trained (0.88). It was still 100% at 300 checks.
- One seed, one training run per model, 360 wishes per set (a 0.3-point difference is 1 wish). Hand features are the old hand rule. Only 7 legal splits per wish (difficulty comes from depth). Same CPU budget as before; no GPU.
- Time: the full run went past 60 minutes (8 parallel trainings, about 30 min for the raw ones).

FILES (C:\Users\ilver\Desktop\AI\toyworld\compgen\)
- PASS_LINES.md, dump.ts (data, imports ../splitter_v2/world.ts), cg.py (train/eval, imports splitter2.py unedited), merge.py, summary.py, verify.ts, analyze.ts.
- Logs: log_dump.txt, log_train_*.txt, log_eval_*.txt, log_summary.txt, log_verify.txt, log_analyze.txt.
- data/: train_all.json, tests.json, BASE/S1/S2/S3 (train.json, model_*_A.npz), results.json, nodes.json, results_verify.json, analysis.json.
- splitter_v2 was not edited.

RE-RUN (Python = %LOCALAPPDATA%\Programs\Python\Python312\python.exe)
1. `node --max-old-space-size=12000 dump.ts` (about 4 min)
2. `python -I cg.py train {BASE|S1|S2|S3} {raw|hand}` (8 runs; raw about 8-30 min each, hand about 1-7 min)
3. `python -I cg.py eval <label...>` (labels S1-raw, S1-hand, S2-raw, S2-hand, S3-raw, S3-hand, BASE-raw, BASE-hand, orig-raw, orig-hand)
4. `python -I merge.py`
5. `python -I summary.py`
6. `node verify.ts`
7. `node --max-old-space-size=8000 analyze.ts`
