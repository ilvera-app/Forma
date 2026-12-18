time: 2026-12-06T07:49:45.227Z
source: agent-a43340ac5dfc6261c.jsonl
(helper output, saved verbatim; not owner text)

N8 (round 3) is done. Both tests I ran FAILED. No breakthrough, and no pass line was moved. Full report: C:\Users\ilver\Desktop\AI\night8\REPORT.md. Ideas: night8\IDEAS.md. Pass lines (written before any result): night8\PASS_LINES.md.

**Ideas.** I wrote 12, all proposals.
- Idea 1 (learn a policy from e2e/training/decisions.jsonl) is dead by looking at the data. Every option gets run anyway, so the order never changes the outcome and there is nothing to learn. 451 rows have 2 options and 193 have 3.
- Ideas 5-12 were not run. The most interesting is idea 6: push synthetic programs through the whole judge. It is the only one that gets round the small-data wall, but it is a large build.

**Test B: grow test inputs from the diff of a bug fix.** FAIL at the early kill.
- Data: the 1,012 real parent/fix pairs, run in the sandbox. Generic probes already show a difference in 26.6% of them.
- Arms: a hand dictionary of 49 edge values (S0). The same plus seeds from the changed lines (S1). A control using seeds from another repo's diff.
- On the first 120 pairs, S1 minus S0 must be at least 3. I got 2 (S0 35, S1 37, control 36), so I stopped and did not run the rest.
- A first run had 21 of 120 pairs failing to load, because I had not stripped TypeScript types (my loader mistake). I fixed that and re-ran the same 120. The old run gave S0 30, S1 32, control 30, so the verdict is the same both times.
- The hand dictionary alone (35 of 120) equals the old generic probes (33 of 120). Seeds from the diff added only 2 pairs. The wall is the same as before: about 30% of pairs show any change on simple inputs.
- The learner on top of it (L1) and the 20-pair hand check were not run.

**Test A: choose the faster solver on real proof goals.** FAIL.
- Data: 360 real SMT goals from 12 PROVEN functions (copied from pv4/data4/goals). I timed z3 and cvc5 on each. Leave-one-function-out boosted trees chose the solver.
- The early kill passed: there is something to choose.

| choice | total seconds |
|---|---|
| oracle | 39.3 |
| hand rule (cvc5 if the goal has `str.` or `seq.` operators, else z3; written before) | 77.1 |
| best fixed solver (cvc5) | 81.7 |
| learned | 87.0 |
| z3 only | 125.5 |
| learned with shuffled labels | 120.2 |

- The learned choice failed both "at most 0.8 x best fixed solver" and "no worse than the hand rule". The shuffled-label control line passed, but trivially, since the shuffled model was much worse.
- The speed gap is per function. isTypeValid is 55.7 s on z3 against 16.8 s on cvc5, and parameterValue goes the other way. 12 functions are too few to learn that from goal text.
- "Predict a timeout" was not tested. All 360 goals come from functions that were already PROVEN, so hard goals were not dumped.

**Suggestion.** Running both solvers and taking the first answer should cut proof time roughly in half with no learning. The oracle is 39 s against 82 s for the best single solver. That is engineering rather than research, and I did not build it.

**Safety and disk.** Third-party JS ran only under node --permission (no writes, no child processes), with a cleared environment and network blocked. z3 and cvc5 only read copies of our own goal files. There were no downloads. Reads of e2e, pv4, pr* and the Lean kernel were read-only; I only copied the goal files. Disk C is at 102 GB free and night8 is 13 MB. My processes have ended; the other node processes on the PC are older and not mine, so I left them.
