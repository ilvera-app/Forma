# Pass lines for compgen (written BEFORE the final run; not to be changed after)

Question: does the learned split picker still work on wishes of a KIND it never saw in training?
Same world, library (6 leaves), split rules, exact checks, and training recipe as splitter_v2 (raw conv model, label A; hand-feature model as comparison).

SHIFTS (decided before any training):
 S1 "x and y together in a branch": train roots have NO if whose then- or else-branch holds both x and y. Test = wishes (10-15 parts) whose smallest program has such an if.
 S2 "depth": train only on nodes with shallowest depth d* <= 2. Test = wishes with d* >= 4 (stricter than the asked "<=3 / 5-7"; the old model, trained on d*<=3, is also tested on d*>=5 as an extra).
 S3 "constants": train roots use only constants 0..1 (no 2 or 3) in their smallest program. Test = wishes whose smallest program has >= 3 constants of value 2 or 3 and at least half of its constants are 2 or 3.
 S4 "other generator": train = the normal training set. Test = behaviours of random programs from a different generator (80% if with a compound condition, 20% add), keeping those with smallest size 10-15 and a split solution.
"Smallest program" = the first program found for that behaviour when enumerating by size (the same one for every run).
CONTROL for every shift: the SAME trained model on unshifted wishes of the same sizes (S1: no x+y-in-branch; S2: d* <= 3; S3: constants 0..1 only; S4: random normal wishes 10-15 parts).

Check budget: leaf checks + split checks, same counting as splitter_v2. Two modes: (a) pure k=1 (one proposal per wish, never retries); (b) widening k=1,2,3.. with checks added up, stop at 300 checks.

LINES (raw conv model is THE model; hand model is only comparison):
 W0. Wrong programs = 0 for every model/mode/set, checked with the python evaluator AND both core.ts evaluators. Any wrong = FAIL of everything.
 G1 (main). Mode (b), 300 checks: shifted solve rate within 10 points of the control solve rate (same model), on AT LEAST 3 of the 4 shifts. Each shifted test set needs >= 200 wishes (else the shift is reported as "too small" and counts as not passed).
 G2 (info, no pass/fail). Same for pure k=1 (within 10 points).
 G3 (info). Same for the hand model, and for the old splitter_v2 raw-A model on the shifted sets.
 G4 (info). Median checks of solved shifted wishes vs control (also within 2x?).
Failures are looked at by hand and explained; that is not a pass/fail line.
