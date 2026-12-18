# N8 pass lines (written BEFORE any result of these tests; 2026-12-06)

Known before writing (from N4/N5 files, not from these tests): 1,012 bug pairs where both sides run (N4 verified, N5 ran).
Generic 1,262 probes show ANY difference between parent and fix in 269 of 1,012 (26.6%). Call this G.
A baseline function-level "informative" count (146) is a different, stricter number. I use G (any difference) as the headline baseline.

## TEST B: probes grown from the diff (the judge = run both versions)
Task: for each of the 1,012 pairs, find an input where parent and fix give different answers.
Arms (same run budget cap per pair: 6,000 calls):
- S0 hand baseline (strong, fixed before): an edge-value dictionary of ~45 values (empty/space/letters/case/digits/unicode/escapes, 0, 1, -1, 0.5, NaN, Infinity, -0, 2^31, 1e21, [], [1,2,3], [[1]], {}, {a:1}, null, undefined, true, false) in every argument slot (full product for arity <= 2, capped random for more).
- S1 = S0 + seeds taken from the diff of that pair (string literals, numbers +-1, regex characters, property names, words from changed lines).
- Control SH: S0 + seeds taken from the diff of a DIFFERENT random pair of another repo.
A distinction counts only if: parent twice gives the same answer, fix twice gives the same answer, and the two differ by value or by error NAME (message-only differences do not count).
Lines:
- K0 (early kill, first 120 pairs in id order): S1 - S0 >= 3 pairs. Else stop, report FAIL.
- B1: S1 >= 40% of 1,012 (G is 26.6%).
- B2: S1 - S0 >= 8 points (seeds matter, not just the dictionary).
- B3: control: (SH - S0) <= one third of (S1 - S0).
- B4: hand check of 20 random pairs that S1 distinguishes and S0 does not: >= 14 of 20 must be inputs that touch the change in the diff (read by me, listed in hand.txt). Noise (random, state, clock, order) counts as no.
- Learner L1 (only if B1-B4 pass): per-pair order of 6 move types learned on train repos (repo md5 mod 3 != 0), test on the rest; metric = number of move types tried before the first distinction. Must be <= 0.85 x the fixed hand order, and a shuffled-label model must not beat the hand order. Not run if B fails.
Failure of any of K0, B1-B4 = FAIL (no "partly").

## TEST A: which solver, how long, on real proof goals
Data: pv4/data4/goals = 360 real SMT goals (all unsat) from 12 PROVEN functions (copied, read-only). Label = real run time of z3 (python, timeout 10 s) and cvc5.exe (timeout 10 s), run twice, min taken.
- K0 (early kill): at least 40 goals with max(time) >= 0.3 s AND at least 10% of goals where one solver is >= 3x faster than the other. Else FAIL: nothing to choose.
- Learner: gradient boosting on token counts / size / depth, leave-one-function-out (12 folds). Choice cost = sum of time of the chosen solver (timeout = 10 s).
- Baselines: best fixed solver; hand rule "cvc5 if goal has string/sequence operators (str., seq.), else z3".
- A1: learned cost <= 0.80 x best fixed solver cost. A2: learned cost <= hand rule cost. A3: shuffled-label control (labels permuted inside each function) cost >= 0.95 x best fixed. Oracle (min of both) is shown only for scale.
- Limit stated now: all 360 goals are from functions that were PROVEN, so hard/timeout goals are absent; this cannot test "predict a timeout".
Failure of K0, A1, A2 or A3 = FAIL.
