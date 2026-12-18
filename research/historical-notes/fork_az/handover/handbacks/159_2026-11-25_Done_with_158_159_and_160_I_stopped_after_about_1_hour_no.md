time: 2026-11-25T08:55:36.964Z
source: agent-a69b7c0149ede898c.jsonl
(helper output, saved verbatim; not owner text)

Done with 158, 159 and 160. I stopped after about 1 hour, not the full 2 hours, because the next steps need a decoder retrain. All work is in model/innov/e158/ (nothing else edited), with one process at a time and about 10 GB RAM free. Seven LOG lines are in model/innov/LOG.md: E158, E159, E159b, E160, E160b, E160c. I messaged main after each of 158, 159 and 160.

**New LOG lines**
- **E158 (surprise as a signal).** I logged the net's log-probability for every decoder sample on 4 layer projects (STEP=16, 259 concept nodes). Outcomes: 146 right, 99 cut-failed (not solved at that node, but cut into children), 10 never solved, 4 built-but-not-right.
  - Surprise of the net's best guess (-lp) separates solved from never-solved with AUC 0.82 (0.84 vs cut-failed), but only 10 never-solved concepts were available.
  - Per-token surprise gives AUC 0.80 (0.63 vs cut-failed).
  - A threshold of -lp > 4 flags 8 of 10 open concepts but also 33 of 146 right ones (23% lost). It cannot be used to say "not sure" without losing right answers.
  - The 4 built-but-not-right concepts look like right ones (0.98–1.25 per token vs 0.84).
- **E159 and E159b (surprise-guided effort).** This was offline, from the E158 log (`out/s16.surp`), not a rerun, so there is no right/time rerun on 3-4 projects.
  - The hard sweep had 31 concepts; 16 were solved.
  - Surprise before the sweep does not predict which sweep wins (AUC 0.67). Skipping high-surprise concepts would lose a right one.
  - The 15 failed sweeps use 65% of the sweep samples.
  - A flat round cap works better. Cap 8 lost 0 of 16 solved and used 86% of the samples. Cap 6 lost 5 and cap 4 lost 7. An older run saw a success at round 8, so cap 8 is not proven safe on this small sample.
- **E160 (the 28 never-solved concepts).**
  - About 15 are number functions with odd float rows: NaN, Infinity, tiny numbers like 1e-315, and half steps.
  - 3 are true/false tests where the test was not found.
  - 3 are lists with a fixed start [2,2,1,x] plus one computed value.
  - 2 are lists of records with fixed pairs.
  - 4 are text tests.
  - 1 is a tiny 7-row table.
  - Missing knowledge:
    - The net vocabulary has 136 tokens and only 14 number constants.
    - It has no abs, min, max, round, pow, toLower or trim.
    - It has no NaN/Infinity rules and no record-list literal.
  - The spec encoder has no attention. It is a hand-built feature vector from 6 random rows, output statistics, and "derived column" matches.
- **E160b (attention substitute).** Because there is no attention, I zeroed each feature block of the spec vector and checked whether the net's greedy program changed. This compares 32 solved (tiny leaves of one project, so the type mix is confounded) against 11 open.
  - Both groups are driven mainly by the types and the output statistics.
  - For open concepts the relation features find almost nothing: best derived-column match is 0.12 vs 0.02 for solved, and none is above 0.9.
- **E160c (idea test: "clean rows first").** I dropped NaN, Infinity and denormal rows and re-measured the relation signal. It rose for only 3 of 28 concepts. One numeric concept fits exactly on clean rows (out = y - 0.5, and the vocab already has sub and 0.5). So this is not a general fix.

**Top 3**
1. The biggest group is the 15 odd-float number functions. The missing piece is the op set and the relation features, not the edge rows.
   - Proposal, not built: add abs/min/max/round and more number constants to the vocabulary.
   - Also add mined 1-2 op columns to the spec features (x-0.5, x*6, list sum, sum/len, floor(x/k)).
   - Then retrain the decoder. That conflicts with the "one model" rule in section 14, so it needs the retrain plan.
2. Surprise is a moderate signal only (AUC about 0.82, 10 open concepts). Do not use it as a gate on right answers. It might help rank which open concepts to learn next.
3. A flat hard-sweep cap of 8 rounds looks like a safe saving of about 14% of the hard-sweep samples (zero loss on 16, small sample). Verify it with a full-set run before adopting.

Scripts: `an158.py`, `attn160.py`, `clean160.py`, `opens.py`, `l16.sh` in e158; the `SURPLOG` and `TABLOG` hooks are in `dec.py`. The plain-words list of open concepts is in `opens15.txt`.
