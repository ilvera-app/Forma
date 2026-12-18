# LP1 PASS LINES (written BEFORE the held-out run of the learned policy; not changed after)

Setup (fixed before any learned run)
- 20 libraries split by library with a fixed seed (split.json): TRAIN 14, TEST (held out) = compare-versions, content-type, jsesc, markdown-table, minimist, tinyduration.
- The learned policy is trained ONLY on logged runs of the 14 train libraries. The 6 test libraries are never used for training.
- Same engines as e2e (typed t2, translator t2, prover p2), same frozen libraries, same gate. Only the policy changes.
- Reward of a function = gate pass (1) + PROVEN typed form (1) + typed form exposed (0.5) + real suspected bug flagged (0.3) - seconds/120.
- "Compute" = sum of the measured seconds of every skill run (per-function skills: measured once, same number for every policy; crate build/assemble/gate: measured in that run). Wall time is also shown.
- "exact" in the table = functions that have a form whose replay against the locked recordings is clean (typed OR translator).
  The e2e column "exact" counted only the translator replay. A policy may skip the translator form for a function whose typed form already replays clean, so I show both columns.

Lines (all must hold on the 6 HELD-OUT libraries, learned vs rule-v1; a failure is listed as a failure)
1. Compute: total learned compute <= total rule-v1 compute.
2. Gate pass (functions): learned >= rule-v1.
3. PROVEN: learned >= rule-v1.
4. Typed (typed form replays clean): learned >= rule-v1.
5. Exact (a clean-replaying form exists): learned >= rule-v1.
6. WRONG / refuted: refuted count learned <= rule-v1, and 0 functions pass the gate with a form that has a replay mismatch.
7. Bugs flagged (functions with a suspected original bug that are flagged): learned >= rule-v1.
8. All 6 crates build.
If any line fails the result is "not passed" and is reported so.
Not a pass line (shown only): the 14 train libraries (they were trained on, so the numbers are optimistic), and the translator-only "exact" column.
