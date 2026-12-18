time: 2026-12-11T14:48:12.872Z
source: agent-acfaebaac9bdf6514.jsonl
(helper output, saved verbatim; not owner text)

INV6 report: Write would not let me create REPORT.md, so the full report is here.

- **Folder:** `C:\Users\ilver\Desktop\AI\fork_az\guided\inv6\`. I copied the code from inv5 and did not change inv5.
- **Pass lines:** PASS_LINES.md was written at 14:55, before any run.
- **Limits:** CPU only, BelowNormal priority, at most 2 runs plus 1 watchdog (40 s) at once. Nothing of mine is still running. Disk C has 92 GB free.
- **MASTER.md:** 7 milestone lines, each with a real time.
- **[POST-HOC]** marks every change I made after seeing a result.

Growth: about 1.0 means linear, 1.15 means n log n, 2.0 means quadratic. "Found" means a law that beats the slow program (worst growth at most slow growth minus 0.3) and has 0 wrong in the C check.

## 1. Plain answer
| goal | result |
|---|---|
| 1. ksmall found | **FAIL.** Not found. |
| 1. Sort, median, search still found | **FAIL.** Sort and search are found, 0 wrong. Median is not found in 600 s: it reached only round 2, and in inv5 it needed round 4. |
| 2. Search in at most ~200 s | **FAIL.** The law was found at 430 s (inv5: 879 s). Half the time, but not 200 s. |
| 3. Unseen tasks | **2 of 4 found**, both 0 wrong: merge and dedup_sorted. topk_large and count_less were not found in 600 s. |

## 2. Runs
Every task uses the same code and the same schedule: round r has size cap 5+r and width 2^r, 600 s cap. Flags SUB=1 RAND=1 FIND=1.

| task | found? | law | round | time found | worst growth | slow growth | wrong |
|---|---|---|---|---|---|---|---|
| search (run 2) | yes | binary search `a[0]<a[(p0+p1)//2] ? F(a,p0,mid) : F(a,mid,p1)` | 3 | 430 s | 0.105 | 0.97 | 0 / 21,865 |
| sort | yes | quicksort, random pivot | 3 | 261 s | 1.158 | 1.94 | 0 / 69,970 |
| median | no | – | reached round 2 | cap | – | 1.97 | – |
| ksmall (run 1) | no | – | reached round 2 | cap | – | 1.91 | – |
| search (run 1) | no | – | reached round 3; cap hit before the right variant | cap | – | – | – |
| **unseen:** merge | yes | quicksort, random pivot | 3 | 261 s | 1.163 | 1.90 | 0 / 23,685 |
| **unseen:** dedup_sorted | yes | `F({x<a[n//2]}) ++ [a[n//2]] ++ F({x>a[n//2]})` | 3 | 351 s | 1.171 | 1.97 | 0 / 20,534 |
| **unseen:** topk_large | no | – | reached round 2 | cap | – | 1.91 | – |
| **unseen:** count_less | no | – | reached round 3 | cap | – | 1.09 | – |

What the unseen laws mean:
- **Merge:** the law is a general sort. It does not use the fact that the two halves are already sorted. A real merge would be linear (about 1.0).
- **dedup_sorted:** the law splits at the middle value and drops repeats. On sorted input the middle pivot is safe. The bad-input finder pushed it only to 1.171.

## 3. What I built
1. **Fillers (sub6.py).** These are pieces that can fill one side of an if-test. For each one I record the probes where it gives the right output.
   - Slot: F(L, x) or take(L, x), where L is any pool list and x is any pool number.
   - Cat: a first piece that gives the longest prefix of the wanted output, then a second piece (a slot or a pool term) for the rest.
   - Fillers count as covers of an if side, just like pool terms do.
2. **Test ranking at each if level:**
   - first, the true side can be filled;
   - then, the else side can be filled, either directly or (at the first level) by one more test;
   - then the test that covers the most probes;
   - then the smallest test.
3. **Caches.**
   - The oracle scan (all outputs of F(L, q) for every q) is cached by list value and probe, across sub-goals and rounds. It hit 99% of the time; for example, 371,908 hits against 0 new scans in one search variant.
   - Successful fills are cached across rounds.

## 4. Why ksmall still fails
- **The fillers do build the right kind of law.** In t9.py (size 7, width 4, k as a parameter) they built cats like `F({x<a[0]}, len({x<a[0]})) ++ F({x>=a[0]}, k-len({x<a[0]}))`.
- **But each cat filler is right on only about 15 of 109 probes.** One reason: the recursive call must shrink, and `{x>=a[0]}` is the whole list when a[0] is the smallest item. The other reason: the first pieces picked are odd lists such as `{x<a[rand(0,n//2)]}`. So no if-test side is ever fully covered, and the run finds 0 candidates.
- **A good ksmall law needs a random pivot.** With a random pivot, the needed parts reach size 9 and more, which means round 4. At this speed, round 4 is not reached in 600 s; round 2 already ends after about 6 minutes.

## 5. Why it is not faster
- The scan cache works, but the scan was not where the time went.
- The time goes to growing the pool, to the number sub-goal searches inside open branches, and to building fillers (up to 17 s per variant at round 3).
- Building fillers adds its own cost. That is why sort (261 s against 69 s) and median (not found against 627 s) got slower than in inv5.
- Search is faster only because of the post-hoc cut of the open-branch budget from 20 s to 5 s.

## 6. Audit
- **Hand bias:**
  - Filler shapes: a slot, or a cat of 2 pieces.
  - First pieces must give the longest prefix.
  - The top W first pieces, the top 2 numbers, 3 masks per pair, 8W options checked for "one more test", and the 15 s filler budget are all my choices. They were fixed before the runs, and the same for every task.
  - take(L, I) is still the hand-added part from inv5.
- **[POST-HOC] changes:**
  1. At 15:07, after run 1, I cut the open-branch budget from 20 s to 5 s (sub5.py inside inv6). Run 1 logs are kept: res/g6_search_run1.*, res/g6_ksmall_run1.*.
  2. At 15:05, a first piece counts only on probes where something remains after it. Sort, median, search and all 4 unseen tasks ran with this rule. ksmall run 1 did not, and I did not rerun ksmall.
- **Unseen tasks:** they were chosen and written in PASS_LINES before any run and never used in the design. No settings were changed for them.
- **C check:**
  - Every picked law has 0 wrong.
  - The C judge caught 3 merge laws that had passed the bounded check but were wrong, for example `{x<=a[n//2]} ++ F({x>a[n//2]})`. On merge inputs the bounded check is too small.
- **Budget:** a 600 s cap per task (inv5 used 900 s). Median might be found with 900 s, but I did not test that.

## 7. Next steps [PROPOSAL]
1. Let a cat filler be right on only part of the probes and split there: use the probes where it is right as the test to look for. Also rank first pieces by small size, not only by prefix length.
2. Real speed: make the pool cheaper (the real cost) and skip variants that keep giving nothing.
3. count_less and topk_large: rerun with a longer cap to see whether they are only slow or truly out of reach.

## Files (in `C:\Users\ilver\Desktop\AI\fork_az\guided\inv6\`)
- PASS_LINES.md
- Code:
  - sub6.py: fillers, test ranking, caches
  - gen6.py: gen5 using sub6
  - tasks6.py: the 4 unseen tasks
  - wd6.ps1: the watchdog
  - sub5.py: HOLE_SEC changed [POST-HOC]
- Hand checks: t8.py and t9.py (ksmall fillers at size 7)
- Results in res\:
  - g6_{search,sort,median,merge,dedup_sorted,topk_large,count_less}_solver_sub1_rand1_find1.json and .log
  - run-1 files: g6_search_run1.*, g6_ksmall_run1.*
  - wd6.log, wd6b.log
