# NC1 PASS_LINES (written BEFORE the final runs; never changed after)

What is built: nc1/eng.ts = bottom-up engine (value pools, value-equal pieces merged, MG2-style lambdas map/filter/fold) + a LEARNED ROLE POLICY
(a net reads the values of every piece on the rows and the target, and scores each piece for every (op, argument slot); only the top-M pieces per
(type, role) are combined; M widens until time is out). Exact checker at the end: all rows + fresh inputs; "correct" = fits all rows and not "over".

Fixed sets
- PROXY: the 1000 sampling-proxy items (dx1/data/items.jsonl). Learning-curve runs use the first 400 of them (100 per size bucket) = PROXY400.
- Baselines at equal time per item (measured in dx1, same items, same checker): f1 net (big_kl1_aug, K96 R4) PROXY400 = 0.6175 (or_base); no-AI enumerator at 2 s = 0.608 (e_full_2000).
  NC1 gets 2 s per item (the net needs about 0.7 s per item; the net + NC1 hybrid is reported as its own line with summed time).
- Training data never contains a proxy item (expression-equal items removed).
- Noise: binomial standard error of the share (about 2.4 points at n=400, 1.5 points at n=1000). "No lift" below 2 standard errors.

PASS lines (ALL needed for "NC1 is the new bottom"; each one is reported on its own)
- A1 PROXY (1000 items, 2 s): NC1 correct >= max(net, unguided enumerator at the same 2 s) + 3.0 points. WRONG/over accepted = 0 means: share of "over" answers <= 1.0%.
- A2 LEARNING CURVE (PROXY400, same 2 s, policy trained on 10% / 30% / 100% of its data): solved share rises at each step by more than 1 standard error (2.4 points) ... or, if the solved share is flat, the line is FAIL even if the net's validation AUC rises. Validation AUC must also rise monotonically.
- A3 ROUND 2 (policy retrained on 100% data + its own search traces): PROXY400 correct >= round 1 + 2.4 points.
- B1 LOOP, layer subset (same projects as r10 lay_base, as many as fit the time; baseline numbers are r10/loopc/out/lay_base.jsonl per project): NC1 inside the loop (realiser) right >= baseline right + 2 x NOISE and at least +5 roots, where NOISE = |lay_base - lay_rest| right on the same projects (floor 2). WRONG = 0.
- B2 LOOP, long30 / long100 / never-solved concepts: right >= baseline right (no loss), WRONG = 0.
- B3 MIGRATION: the 6 mg2 migration libraries: rebuilt > 6 of 35 concepts, WRONG = 0.
- C   Equal time: B-lines compare total wall seconds; NC1 may use at most the baseline's wall time (+10%).

Verdict rules
- NC1 is "go" only if A1, A2, A3 and B1 pass with WRONG 0. Any line not run, or run on too few items to decide, is FAIL for that line (not "partly").
- A line that could not be run in the time budget is written as NOT RUN and counts as not passed.
