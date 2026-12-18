# N9 PASS LINES (written BEFORE any timing)
All must hold, else the real path stays unchanged:
1. Recheck of all 67 PROVEN functions with the race on: 67/67 PROVEN, 0 REFUTED, 0 other.
2. Total recheck time (sum of per-function seconds, race vs plain z3, same machine, 2 jobs each, run one after the other, no sleep inside) at least 25% lower.
3. Solver disagreements (log n9/out/race_disagree.log): 0 unexplained. Any disagreement is a stop and is analysed by hand.
4. Planted bugs (pr4/hand/*.rs: vi_h1..4, sd_h1..4, pr4/demo/clone_alias.py, loop_heap.py): 0 come out PROVEN with the race (a plant that was PROVEN before and shown to be the same program stays as it was: sd 2 of 10).
5. Unit test: a faked cvc5 'sat' against z3 'unsat' gives UNKNOWN and a loud log line; a cvc5 timeout never gives a verdict.
6. Lean kernel sha a109d06941d54fd4 unchanged.
Standard read from pv4: the real path uses z3 alone (one confirmation). cvc5 re-check (dual.py/dualcheck.py, DUAL=1) is an optional offline tier (PROVEN-2), not part of migrate.sh. So racing is allowed everywhere; the offline cvc5 tier stays as it is.
