# N9 report: race z3 + cvc5 (NOT installed, real path unchanged)

## Short
Race is sound and proves more, but time gain is 22.4%, below the 25% line. So: NOT installed.

## What exists
- n9/race.py: hook on z3 Solver.check. z3 runs; after 0.3 s cvc5 starts on the same goal. cvc5 "unsat" first -> z3 interrupted, unsat. cvc5 "sat" is never used alone (z3 has the model). z3 unsat vs cvc5 sat -> UNKNOWN + loud log. cvc5 timeout/unknown is never a verdict. cvc5 never gets more time than z3's limit.
- pv4 standard: real path uses z3 alone (one confirmation). cvc5 re-check is an offline extra (DUAL=1, PROVEN-2), not in migrate.sh. So racing is allowed everywhere; the offline tier is untouched.
- Install would be: copy n9/race.py to pv4/ and add 1 line to e2e/pv_glue.py (as in n9/pv_glue_n9.py). Not done.

## Pass lines (n9/PASS_LINES.md, written before timing)
1. 67/67 PROVEN with race: PASS (one job at a time, redone from zero: 67 PROVEN, 0 REFUTED).
2. Time at least 25% lower: FAIL. One job each, same machine: race 1322 s, plain z3 1704 s = 22.4% lower. (Plain z3 had 66 PROVEN + 1 UNKNOWN: fast-diff/diff_commonPrefix, 872 s timeout; race proved it in 728 s.) On the 66 both-proven functions: 594 s vs 832 s = 28.6% lower, but that leaves out the function plain z3 failed, so I do not count it as the pass.
3. Disagreements: 0 (3086 solver checks, 535 raced, cvc5 won 177, z3 won 358, no disagree line, no log file).
4. Plants: INCOMPLETE. percentile/validateInput vi_h1..h4: REFUTED, UNKNOWN, REFUTED, UNKNOWN (same as before, none PROVEN). suncalc sd_h1..h4 and the 2 demos (pr4/demo) NOT run: the system killed the job for low memory during sd_h1; I killed my own leftover processes.
5. Unit test: PASS (fake cvc5 sat vs z3 unsat -> UNKNOWN + log; cvc5 unknown never a verdict). Not tested with a real goal: z3 sat vs cvc5 unsat.
6. Lean kernel untouched (no Lean file touched; sha not re-computed by me).

## Finding about the plain-z3 baseline (coordinator question 1)
Plain z3 is timing sensitive. content-type/isTokenValid alone: plain run 1 BOUNDED (257 s), plain run 2 UNKNOWN (616 s, timeout on 10 of 14 goals), plain in the one-job full run PROVEN (277 s). With race: PROVEN in 98, 99 and 94 s. So the earlier BOUNDED was not a real change; it is z3 timeout luck, and race makes it stable and about 3x faster. Other big gains: word-wrap/trimEnd 180 -> 121 s.
The earlier 2-job plain baseline (1298 s, 66 PROVEN + 1 BOUNDED) is not comparable to the 1-job runs (diff_commonPrefix finished there).

## Why not installed
Pass line 2 failed (22.4% < 25%) and pass line 4 is incomplete. Real path unchanged. If the owner accepts "22% faster and stable instead of flaky", the install is the 2 steps above, after the missing plants (sd_h1..h4, demos) are run when memory allows: `bash n9/plants.sh` (stops itself under 3 GB free).

Files: n9/race.py, pv_glue_n9.py, recheck_n9.py, plants.sh, unit_test.py, PASS_LINES.md, progress.md, out/ (race1job.jsonl, base1job.jsonl, tok_*.jsonl, hand_race.log).
