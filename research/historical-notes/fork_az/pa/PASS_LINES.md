# E7a pass lines (written 2026-12-06 BEFORE any rebuild number; only question-trajectories had been run)

Question: does asking the best question (few adaptive rows) rebuild more HELD-OUT real functions than fixed examples?
Setup = night2/b rebuild, STRICT exclusions of night3/b (relatives, same author/repo, shared deps), same memory (2,447 functions), same BUILD search, same unseen test inputs and REBUILT rule (>=99% all, >=95% interesting).
Targets: the first N=120 (by random rank) of the 240. Rows come from the 631 "example" inputs. Test inputs never used as rows.
Arms at the SAME k (5, 10, 20):
1 fixed = night2/b rows (half chosen "informative" using the TARGET's answers: a gift to this arm)
2 adaptive = one row at a time, max-disagreement (most even split) among the current best-scoring candidate set
  (programs with fewest misses so far; start = all memory functions; at 4, 9, 14 rows the BUILD search adds its chains/glue/quilts). Answer = hidden target output.
3 random rows (seeded). 4 shuffled control = the adaptive row list of a DIFFERENT target, answered by this target.
Metric: BUILD rebuilt count (also NN = finding only). Paired by target, 95% bootstrap over libraries.

Pass lines
- EARLY KILL: adaptive at k=5 <= fixed at k=5 (BUILD rebuilt count) -> stop, report FAIL.
- A1: adaptive at k=10 >= fixed at k=20 (BUILD count, same or fewer rows).
- A2: adaptive at k=20 >= fixed at k=20 + 5 points, paired, and the 95% range lower end > 0.
- Control: shuffled must be <= random + 2 points (else the test is broken).
A pass needs A1 and A2. Anything else (random arm, NN, k=10 vs fixed k=10) is reported but cannot rescue a fail.
Extra report: finding vs building = for adaptive wins, how many are also found by NN (single memory piece) vs BUILD-only; hand check of BUILD-only wins.
Limits stated up front: the target is a real function NOT in memory (unlike taste/t3 where it was in the pool), so adaptive questions can only help if some candidate is close.
