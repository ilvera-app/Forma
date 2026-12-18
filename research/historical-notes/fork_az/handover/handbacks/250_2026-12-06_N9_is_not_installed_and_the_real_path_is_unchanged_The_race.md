time: 2026-12-06T09:24:26.192Z
source: agent-a82eaa88f2d30d0a3.jsonl
(helper output, saved verbatim; not owner text)

N9 is not installed and the real path is unchanged. The race gives a 22.4% time gain, under the 25% pass line. The plant check is also incomplete, because the system killed the job for low memory during sd_h1. Full report: C:\Users\ilver\Desktop\AI\n9\REPORT.md.

**Pass lines**
1. FAIL on time (line 2). One job at a time, same machine, all 67 functions. The race took 1322 s and plain z3 took 1704 s, so 22.4% lower.
   - Plain z3 gave 66 PROVEN and 1 UNKNOWN (fast-diff/diff_commonPrefix, a 872 s timeout). The race proved that one, in 728 s.
   - On the 66 functions both proved, it is 594 s against 832 s, 28.6% lower. I do not count that as a pass, because it leaves out the function plain z3 failed.
2. PASS: 67 of 67 PROVEN with the race, rerun from zero after the crash. 0 REFUTED.
3. PASS: 0 solver disagreements. There were 3086 solver checks, 535 raced, cvc5 won 177 and z3 won 358. No disagreement line or log file.
4. INCOMPLETE: the plants.
   - percentile/validateInput vi_h1..h4 gave REFUTED, UNKNOWN, REFUTED, UNKNOWN, the same as before. None came out PROVEN.
   - suncalc sd_h1..h4 and the two pr4/demo files were not run. The memory kill hit during sd_h1.
5. PASS: unit test (n9/unit_test.py). A faked cvc5 "sat" against z3 "unsat" gives UNKNOWN plus a loud log line, and a cvc5 unknown never gives a verdict. I did not test z3 sat against cvc5 unsat with a real goal.
6. Lean kernel: I touched no Lean files. I did not recompute the sha.

**Your question 1: the isTokenValid BOUNDED**
It is timing luck in plain z3, not a real change.
- Plain z3, content-type/isTokenValid on its own: BOUNDED in 257 s, then UNKNOWN in 616 s (timeout on 10 of 14 goals). In the one-job full run it was PROVEN in 277 s.
- With the race: PROVEN in 98, 99 and 94 s.
- The earlier 2-job plain baseline (1298 s, 66 PROVEN and 1 BOUNDED) cannot be compared with the 1-job runs.

**Soundness and standard**
- Standard in pv4: the real path uses z3 alone, which is one confirmation. The cvc5 re-check is an offline extra (dual.py and dualcheck.py, with DUAL=1) that migrate.sh does not run. So racing is allowed everywhere, and that offline tier is untouched.
- Rules in n9/race.py:
  - A cvc5 "unsat" arriving first wins, and z3 is interrupted.
  - A cvc5 "sat" is never used alone, because z3 has the model.
  - z3 unsat against cvc5 sat gives UNKNOWN and a loud log.
  - A timeout or unknown is never a verdict.
  - cvc5 never gets more time than z3's own limit.

**Install, if you accept 22% faster and stable instead of flaky**
- Copy n9/race.py into pv4/.
- Add one line to e2e/pv_glue.py, as in n9/pv_glue_n9.py.
- First run `bash n9/plants.sh` for sd_h1..h4 and the demos. It stops itself under 3 GB free.

I killed my leftover prover and cvc5 processes. Free memory is now about 8 GB. Disk use is tiny.
