time: 2026-12-07T16:32:18.761Z
source: agent-ae35357f725e145d0.jsonl
(helper output, saved verbatim; not owner text)

E7a (Path A) result: FAIL. Asking the best question did not improve rebuilding of held-out real functions, so I stopped at the early kill line.

**Setup.** Same task as night2/b with the strict exclusions from night3/b: same 2,447-function memory, same BUILD search, same unseen test inputs, same REBUILT rule. I used the first 120 of the 240 targets. The pass lines are in fork_az/pa/PASS_LINES.md, written before any rebuild number. The adaptive arm picks one row at a time by max-disagreement among the best-scoring candidates. The BUILD search adds its chains and glue to the candidate set at 4, 9 and 14 rows.

**Results at k=5, 120 targets, BUILD rebuilt:**

| Arm | Rebuilt |
|---|---|
| Fixed (night2/b rows) | 34 (28.3%) |
| Adaptive | 32 (26.7%) |
| Random rows | 29 (24.2%) |
| Shuffled control (another target's adaptive rows) | 30 (25.0%) |

- **Kill rule.** Adaptive at k=5 is not above fixed at k=5 (32 vs 34), so the early kill fired. The k=10 and k=20 runs (A1 and A2) were not run.
- **Paired differences** (95% range over libraries):
  - Adaptive minus fixed: -1.7 points (-5.1 to +1.6), which is no difference.
  - Random minus fixed: -4.2 points (-7.8 to -0.9).
  - Adaptive minus random: +2.5 points, which is within noise.
- **The control behaved.** Shuffled is 30, close to random's 29 and well inside the +2 point line.
- **The fixed arm has a gift.** night2/b chooses half of its rows as "informative" using the target's own answers. That is worth about 4 points over random rows, and adaptive wins back most of it without peeking.
- **Finding vs building.** The only BUILD-only success (BUILD yes, NN no) at k=5 is "/" + x, which is trivial constant-text glue. It is the same target in all three arms (fixed, adaptive, random). All differences between arms are therefore just finding a single memory piece, with no real building to hand check.
- **What limits it.** The target is held out, unlike taste/t3 where it was in the pool.
  - Only 50 of 120 targets have any memory piece or glue program that matches the target on all 631 row inputs. For the rest, no candidate is close, so questions have nothing to narrow.
  - This agrees with night2/b ("number of examples hardly matters") and night3/b. The wall is memory coverage, not which rows are asked.

**Caveats:**
- Only k=5 was run for all arms, so a larger k helping adaptive is untested. night2/b suggests it won't.
- A different candidate set (for example weighting by misses) might change things.
- One draw per arm, 120 targets, and an error bar of about ±3 points.
- I checked my refactored search on 4 k=20 targets and the numbers match night3/b. I did not check fixed k=5 against the old night2/b k=5 numbers, because the strict exclusions mean they shouldn't match exactly.
- One runner crash was my own bug in parsing a log line. I fixed it, resumed, and kept the finished results.

**Safety:**
- Third-party code ran only under node --permission (no writes or child processes, cleared environment, network blocked).
- One process at a time at Idle priority, with node RSS at most about 650 MB.
- Outputs are 1.4 MB and disk C has about 110 GB free.
- Nothing in e2e/, pv4/, night*/ or the Lean kernel was changed. My processes have finished; the other node processes on the PC are not mine.

**Next ideas (untested):**
1. Grow the memory instead (night3/b growth curve).
2. Ask a few extra questions only when several pieces tie on fitting all the examples (night3/b: 60 to 66 of 240).
3. Pair-aimed questions once only twins remain (taste/t3 idea 1).

Files are in C:\Users\ilver\Desktop\AI\fork_az\pa:
- REPORT.md
- PASS_LINES.md
- search_a.js
- pcommon.py
- build_tasks.py
- t_traj.py
- t_eval.py
- score_pa.py
- traj.jsonl
- ev5.jsonl
- ev5b.jsonl
