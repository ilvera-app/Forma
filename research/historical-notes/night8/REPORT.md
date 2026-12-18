# N8 report: judge as teacher (2026-12-06)

## Short answer
- 12 ideas written (IDEAS.md). All proposals. Idea 1 (learn a policy from decisions.jsonl) is dead by inspection: every option is run anyway, so order changes nothing.
- I ran 2 tests. Pass lines were written first (PASS_LINES.md). BOTH FAILED.
- No breakthrough. No lines moved.

## Test B: grow test inputs from the diff of a bug fix (FAIL at the early kill)
- Data: 1,012 real bug pairs (parent/fix), both run in the sandbox (node --permission, no writes, no child processes, empty environment, network blocked). Generic probes (1,262) already show a difference in 269 (26.6%).
- Arms: S0 = my hand dictionary of 49 edge values. S1 = S0 + seeds from the changed lines (strings, numbers +-1, regex characters, property names, words). Control = seeds from another repo's diff.
- Early kill K0 (first 120 pairs): S1 minus S0 must be >= 3 pairs. Result 2 (S0 35, S1 37, control 36). FAIL. I stopped, no full run.
- A first run had 21 of 120 pairs failing to load (TypeScript types not stripped, my loader mistake, same as N5). I fixed the loader (used night4/closure.js output) and re-ran the same 120: the result above. First run: S0 30, S1 32, control 30. Same verdict both times.
- What it shows: the dictionary alone (35 of 120) equals the old generic probes (33 of 120). Seeds from the diff add 2 pairs (ansi-regex: an option object `{onlyFirst:1}`; ansi-styles: a property name). Same wall: about 30% of pairs show any change on simple inputs; the rest need realistic structured inputs.
- Not tested: the learner on top (L1), the 20-pair hand check (no new pairs worth it). Not claimed.

## Test A: pick the faster solver for real proof goals (FAIL)
- Data: 360 real SMT goals from 12 PROVEN functions (pv4/data4/goals, copied; z3 5.4.1 and cvc5, 10 s limit, min of 2 runs). All goals answered unsat except 3 z3 timeouts.
- K0 passed: 118 goals take >= 0.3 s on one solver; the solvers differ a lot (oracle pick 39 s, z3 only 125 s, cvc5 only 82 s). So there is something to choose. (The "3x faster" part of K0 is met mostly by millisecond noise; I do not count it as meaning.)
- Leave-one-function-out, boosted trees on token counts and size, choose the faster solver:
  | choice | total seconds |
  |---|---|
  | learned | 87.0 |
  | best fixed (cvc5) | 81.7 |
  | hand rule (cvc5 if goal has str. or seq. operators, else z3), written before | 77.1 |
  | oracle | 39.3 |
  | learned with shuffled labels | 120.2 (mean of 5) |
- A1 (learned <= 0.8 x best fixed = 65.4): FAIL (87.0). A2 (learned <= hand rule): FAIL. A3 (shuffled control no good): passes, trivially.
- Reading (mine, not proven): the speed gap is per function (isTypeValid: z3 55.7 s vs cvc5 16.8 s; parameterValue the other way), and 12 functions give too little to learn that from goal text. The simple rule beats the learner.
- Limit: all goals are from functions that got PROVEN. Hard or timed-out goals were not dumped, so "predict a timeout" was NOT tested.

## What I think
- The judge is exact, but the learner still has only a few dozen functions' worth of independent examples in each place I looked (12 functions, 181 functions, 1,012 pairs of 69+ repos). Same wall as before, just seen from the judge side.
- Cheap next step with real signal: the oracle gap in test A (87 s vs 39 s, hand rule 77 s). A portfolio (run both solvers, take the first answer) would cut proof time about in half with zero learning. That is engineering, not research, and I did not build it.
- Not done: ideas 5-12 (IDEAS.md). Idea 6 (synthetic programs through the whole judge) is the only one that gets round the small-data wall; it is a large build.

## Safety
Third-party JS only under node --permission (no writes, no child processes), empty environment, network blocked. cvc5/z3 only read copies of our own goal files. No downloads. e2e, pv4, pr*, Lean kernel read-only (goals copied). Disk C 102 GB free, night8 is 13 MB. My processes have ended. Other node processes on the PC are older and not mine; I left them.

## Files (night8/)
PASS_LINES.md, IDEAS.md, REPORT.md; B: harness8.js (h8_pre.js, h8_body.js), run8.py, ts8.py, b_an.py, b_out.jsonl (120 pairs), b_out_run1_tsbroken.jsonl; A: a_time.py, a_an.py, a_times.jsonl, goals/.
