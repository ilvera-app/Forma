time: 2026-12-06T08:09:26.129Z
source: agent-a82eaa88f2d30d0a3.jsonl
(helper output, saved verbatim; not owner text)

N9 is NOT finished and NOT installed. The real path is unchanged.

What I did:
- Built n9/race.py. It races z3 and cvc5 on every Solver.check and is switched on by a hook, so no real file changed. z3 runs in-process. If z3 is not done after 0.3 s, cvc5 starts.
- cvc5 "unsat" arriving first wins and z3 is interrupted. cvc5 "sat" is never used alone, because z3 holds the model. A cvc5 timeout or unknown is ignored and never counts as proven.
- z3 unsat against cvc5 sat gives UNKNOWN and a loud log line.
- Unit test n9/unit_test.py passes: a faked disagreement gave UNKNOWN plus the log line, and a cvc5 unknown gave no verdict. I did not test the other direction (z3 sat against cvc5 unsat) with a real goal.
- Standard in pv4: the real path uses z3 alone, which is one confirmation. The cvc5 re-check (dual.py and dualcheck.py, with DUAL=1) is an offline extra. So racing is allowed everywhere, and that offline tier is untouched.
- Pass lines are written in n9/PASS_LINES.md, before any timing.

Results:
- Baseline recheck with plain z3, 2 jobs, real glue: 66 PROVEN and 1 BOUNDED (content-type/isTokenValid). Summed time is 1298 s, wall time 917 s. So even the baseline did not give 67/67 now. The old pr4 run had all 67 PROVEN, at 2191 s.
- Race run: the system killed it for low memory after 32 of 67 functions.
  - The first 6 functions came out PROVEN as in baseline. They are tiny at 2-3 s each, so there was no gain to see.
  - isTokenValid then returned "no result" after 41 s.
  - The 24 functions after it returned "no result" in 0 s each, 25 rows in all. I read these as the memory crash, but I have not proven that race.py is not at fault. They count as FAIL.
  - 0 solver disagreements were logged.
- Not done: the full race run, the planted-bug check (pr4/hand and pr4/demo), and the time comparison.
- Pass lines 1 (67/67 PROVEN) and 2 (at least 25% faster) are not met. The task rule says leave the real path unchanged in that case.
- I killed my leftover python and cvc5 processes. The Lean kernel was not touched. Disk use is small.
- I did not restart the race run, because the system said not to. To continue, free memory first, then run `bash n9/run_set.sh race C:/Users/ilver/Desktop/AI/n9/pv_glue_n9.py`. It can resume, and the plants come after it.

Files, all in C:\Users\ilver\Desktop\AI\n9:
- race.py
- pv_glue_n9.py
- recheck_n9.py
- run_set.sh
- unit_test.py
- PASS_LINES.md
- progress.md
- REPORT.md
- out/ (base.* and race.* results)
