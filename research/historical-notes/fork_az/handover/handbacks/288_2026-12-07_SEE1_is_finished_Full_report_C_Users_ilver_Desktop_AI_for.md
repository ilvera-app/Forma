time: 2026-12-07T19:49:46.732Z
source: agent-a62e16b5f5d02bf21.jsonl
(helper output, saved verbatim; not owner text)

SEE1 is finished. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\see1\REPORT.md. Pass lines were written first, in PASS_LINES.md in the same folder.

**Verdict:** learning from seeing code run works on toy exact programs. It fails on real functions at this data size. It adds nothing to raw behaviour for finding same-meaning code.

**Part 1, exact worlds (6-variable boolean, and u8 arithmetic):**
- Setup: 40,000 train programs of at most 15 nodes. Test sets are 2,000 small and 2,000 larger programs (21-31 nodes), none seen in training.
- The tree net passes every line (kill, E1, E2, E3), with 2 seeds.

| world, size | model per-bit | model exact-match | best control exact-match |
|---|---|---|---|
| bool, small | 0.90 | 0.49 | 0.11 |
| bool, larger | 0.85 | 0.18 | 0.06 |
| u8, small | 0.74 | 0.11 | 0.005 |
| u8, larger | 0.68 | 0.022 | 0.002 |

- It does not just memorise tree shapes. The shape controls score near 0, and the shuffled-output model equals the constant predictor.
- It is only approximate on larger programs. The u8 larger exact-match of 0.022 is above the controls but tiny.
- The aux execution-trace target helps u8 on small programs (exact 0.107 vs 0.035) and nothing on larger ones. It does not help bool.
- The transformer is worse than the tree net everywhere.

**Part 2, real functions:**
- Data: 1,411 night4 units that run alone, re-run on 1,262 probes under node --permission. All 1,411 recorded.
- Setup: 4 package-held-out folds, with each question group inside one fold. 2 seeds, small GNN.
- The "throws or not" kill line FAILED: +0.014 over the best baseline (95% interval -0.021 to +0.049; the line was +0.02).
- Only the output-type head clearly wins (+0.110). The value head gains +0.033.
- The equals-input head is worse than the majority-by-input-kind baseline.
- The all-six-right (rich) accuracy is 0.31 against 0.29 for the best baseline, interval -0.02 to +0.07. That line FAILS.

**Part 3, same-meaning search:**
- Only 99 of the 183 questions survive, because only the runnable units can be re-run.
- Candidates are the roughly 350 functions in the same fold. The numbers are not comparable to night2's 0.329 and 0.346. I recomputed the baselines on the same candidates.

| arm | MRR |
|---|---|
| words | 0.454 |
| raw behaviour | 0.584 |
| encoder vector (Z), trained | 0.205 |
| Z untrained | 0.233 |
| Z shuffled-trained | 0.138 |
| predicted-behaviour profile, trained | 0.134 |
| raw + Z | 0.585 |
| raw + Z shuffled | 0.606 |

- R1 to R4 all FAIL. Z is below words and below raw behaviour by about 0.25 or more.
- Z trained does not beat the untrained net (-0.03). The interval against the shuffled net is -0.04 to +0.17.
- Fusion with raw behaviour gives +0.001 over raw and -0.021 against fusion with the shuffled model.
- Hand check: the top-1 hits are text-shape near-copies (deep-equal, capitalize/ucfirst, flatten, levenshtein). Misses include pluralize vs pluralize-esm at rank 123.

**Why it fails (checked after, not a pass line):** about 1,060 training functions per fold against 40,000 programs in the toy worlds. The 6 output heads are still coarse. Real code uses strings and objects, while the toy worlds are closed arithmetic.

**3 best next ideas:**
1. Make roughly 20 times more real training data. Run the night4 extractor on the 3,000 training-side functions that have no units, plus more packages. Redo Part 2 once.
2. Pretrain the tree net on unlimited toy programs, then fine-tune on real functions.
3. Use the net as a fast guess of a program's table, with the interpreter verifying it ("guess then verify"). Skip meaning-by-prediction.

**Drop this line if:** idea 1 still gives throws and rich accuracy no better than "majority by input kind".

**What I did:**
- Own harness and drivers are in fork_az/guided/see1. I copied the night4 harness there and changed only the copy.
- I did not touch e2e, pv4, night*, fork_az/work or the Lean kernel. Third-party code ran only under node --permission.
- My queues are finished and I left no process of mine running. Disk C has about 104 GB free.
- Other python and node processes on the PC belong to other jobs.
- The CPU was contended by those other jobs. That made runs slower but did not change the numbers.

**Files, all in C:\Users\ilver\Desktop\AI\fork_az\guided\see1:**
- REPORT.md, PASS_LINES.md
- exact.py, real.py, rec_harness.js, rec_run.py, prep.py, common2.py, base.py, analyze1.py, analyze2.py
- results/part1_table.txt, results/part23_table.txt
- rec.jsonl (recorded outputs)
