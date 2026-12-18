time: 2026-12-11T14:04:40.261Z
source: agent-ab9271136ebe20df1.jsonl
(helper output, saved verbatim; not owner text)

# LAD2 report: can the library help without slowing other tasks? (14:03 to 15:05) [PROPOSAL test]

The tool would not let me write REPORT.md, so the full report is here.

- **Folder:** C:\Users\ilver\Desktop\AI\fork_az\guided\lad2\
- **Pass lines:** PASS_LINES.md was written before any run. Every pilot change and restart is added to it, with its time.
- **Limits:** CPU only, BelowNormal priority, at most 3 of my processes at a time. None are still running (the 2 gen6.py processes belong to the other agent).
- **Disk:** C has 92 GB free.
- **MASTER.md:** milestone lines added.

## 1. Plain answer
**PASS: FAIL.** Lines 1, 2 and 4 pass for LIB-PICK. Line 3 fails for both new arms.
- Line 3 needs 3 later tasks that both NOLIB and the new arm solve, with the new arm 3x cheaper.
- NOLIB solved only 4 tasks: max, min, sort, sorted_distinct. These are base tasks and need no library.
- So no task was left that could be 3x cheaper. As written, line 3 could not be met on this ladder.

**What worked (main order):**
- **LIB-PICK solved 14 of 18.** NOLIB solved 4. LIB (lad1 style) solved 2 of the first 10.
- **LIB-PICK was never slower than NOLIB.** On the 4 tasks both solved, the filter offered no parts, so the pool stayed small:

| task | NOLIB | LIB-PICK |
|---|---|---|
| max | 2.2 s | 2.3 s |
| min | 1.5 s | 1.5 s |
| sort | 3.9 s | 4.4 s |
| sorted_distinct | 3.0 s | 3.2 s |

- **LIB lost even min** (120 s). It also lost sort and sorted_distinct. This is lad1's pool bloat, and it was worse here.
- **10 tasks were solved only by reusing old laws.** NOLIB failed all 10 in 120 s:
  - range, count_max, count_distinct, all_distinct
  - median, second smallest, third smallest, three smallest
  - max − median, count below median
- **LIB-FIRST solved 11 of 18 but failed line 2.**
  - sort took 10.1 s against NOLIB's 3.9 s.
  - sorted_distinct took 8.6 s against NOLIB's 3.0 s.
  - The cause: checking candidates from the side pool costs time, even with a time cap.
- **0 wrong in C.** 36 laws across all arms and orders, each run on 70,082 inputs.

**Order matters a lot, and a bad order brings the slowdown back.**
- When sort is solved before max, the filter offers L_sort to max, because the last item of a sorted list is the max.
- That part is relevant but heavy, so it bloats the pool:
  - shuffle 1: max failed;
  - shuffle 2: max took 34.8 s;
  - NOLIB solves max in 2.2 s.
- So "never slower" holds only in the main order. It is not shown in general.

## 2. Pass lines (main order)
| line | LIB-FIRST | LIB-PICK |
|---|---|---|
| 1. solves at least as many as LIB | PASS (11 vs 2 of 10) | PASS (14 vs 2 of 10) |
| 2. never slower than max(2x NOLIB, 5 s) | **FAIL** (sort 10.1 vs 3.9; sorted_distinct 8.6 vs 3.0) | PASS (worst: sort 4.4 vs 3.9) |
| 3. at least 3 later tasks, solved by both, 3x cheaper | **FAIL** (0) | **FAIL** (0: both solve only 4 base tasks, which need no library) |
| 4. 0 wrong in C | PASS (11 laws) | PASS (14 laws) |

**[POST-HOC] view, not a pass line.**
- On the 10 tasks only the library arms solved, LIB-PICK built 1,749 to 27,019 terms, and 112,158 for median.
- NOLIB built about 390,000 to 400,000 terms per task in 120 s and found nothing.
- So LIB-PICK was at least 3.5x cheaper on median and 14x to 230x cheaper on the other 9.
- This is a lower bound against a search that failed, not "both solved".

## 3. Per task, main order
Each cell: solved / CPU seconds / terms built [library parts in the law].

| # | task | NOLIB | LIB | LIB-FIRST | LIB-PICK |
|---|---|---|---|---|---|
| 1 | max | yes / 2.2 / 23,623 | yes / 2.4 / 23,623 | yes / 2.3 / 23,623 | yes / 2.3 / 23,623 |
| 2 | min | yes / 1.5 / 23,621 | **no** / 120 / 2,309,955 | yes / 2.5 / 32,241 | yes / 1.5 / 23,621 |
| 3 | range | no | no | yes / 1.4 / 17,701 (side) [V_max, V_min] | yes / 1.0 / 11,719 [V_max, V_min] |
| 4 | count_max | no | yes / 0.8 / 8,719 [V_max] | yes / 0.7 / 6,117 (side) [V_range, V_max] | yes / 0.6 / 8,719 [V_max] |
| 5 | is_sorted | no | no | no | no |
| 6 | sort | yes / 3.9 / 23,203 | **no** | yes / **10.1** / 44,409 | yes / 4.4 / 23,203 |
| 7 | sorted_distinct | yes / 3.0 / 23,716 | **no** | yes / **8.6** / 44,215 | yes / 3.2 / 23,716 |
| 8 | count_distinct | no | no | yes / 0.3 / 1,432 (side) | yes / 0.3 / 1,846 [L_sorted_distinct] |
| 9 | all_distinct | no | no | yes / 2.9 / 10,105 (side) | yes / 0.3 / 2,126 [L_count_distinct ×2] |
| 10 | median | no | no | no | yes / 45.8 / 112,158 [L_sort] |
| 11 | second_smallest | no | (stopped) | yes / 0.3 / 1,827 (side) | yes / 0.3 / 1,749 [L_sort] |
| 12 | third_smallest | no | | yes / 0.5 / 2,056 (side) | yes / 1.0 / 6,720 [L_sort ×2] |
| 13 | three_smallest | no | | yes / 1.1 / 2,300 (side) | yes / 9.5 / 27,019 [L_sort ×3] |
| 14 | three_largest | no | | no | no |
| 15 | second_largest_distinct | no | | no | no |
| 16 | max_minus_median | no | | no | yes / 1.4 / 12,490 [V_max, V_median] |
| 17 | count_below_median | no | | no | yes / 1.7 / 9,200 [V_median] |
| 18 | mode | no | | no | no |
| | **solved** | **4 / 18** | **2 / 10** | **11 / 18** | **14 / 18** |

"(side)" means the law was found in LIB-FIRST's small side pool.

**Laws found.** All have worst growth 1.25 or less, with the own-rule killer in the judge:
- **sort:** `F({x<a[rand(n)]}) ++ {x==a[rand(n)]} ++ F({x>a[rand(n)]})`, a random-pivot quicksort.
  - The killer rejected the fixed pivots a[0], a[1] and a[n//2]. Lad1's a[n//4] trick is gone.
- **range:** `[V_max(a) - V_min(a)]`. This needs one value type, so lad1 could not write it.
- **count_max:** `[len({x in a | x >= V_max(a)})]`
- **count_distinct:** `[len(L_sorted_distinct(a))]`
- **all_distinct:** `L_count_distinct({x in L_count_distinct(a) | x >= n})`. Odd but correct.
- **median:** `[L_sort(a)[(n-1)//2]]`
- **max_minus_median:** `[V_max(a) - V_median(a)]`
- **count_below_median:** `[len({x in a | x < V_median(a)})]`
- **min (shuffle 1):** `F(L_three_smallest(a))`, the min of the three smallest.

## 4. Shuffled orders (LIB-PICK only)
| order | solved | what changed |
|---|---|---|
| main | 14 / 18 | as above |
| Random(1) | 8 / 18 | Lost: max (L_sort was offered and bloated the pool), range, count_max, max − median, count below median, second smallest. Got min through three_smallest. |
| Random(2), stopped at 12 of 18 | 3 / 12 | Tasks that need sort came before sort, and failed. Max came after sorted_distinct and took 34.8 s. |

- The order effect is large, as in lad1.
- Parts help only when they are invented before the tasks that need them.
- A part can be relevant and still too heavy for a base task.

## 5. Reuse, leaks, cheat audit
- **Reuse is real.** Parts used in LIB-PICK's winning laws (main order):

| part | used in |
|---|---|
| L_sort | 4 laws |
| V_max | 3 laws |
| V_median | 2 laws |
| V_min, L_sorted_distinct, L_count_distinct | 1 law each |

- LIB-FIRST's side pool also reused L_sort, L_second_smallest, L_third_smallest, L_min, L_count_max and L_count_distinct.
- The Stitch-style shared parts were again small, for example a[0], a[1], drop(a,1) and L_sort(a)[1].
- **No leaks:** 0 in all runs. Before each task was solved, no library part gave its answers on the probes.
- **Library parts run their own accepted law,** never the reference answer. The C program compiles the whole chain of laws.
- **Same for every arm:** probes, bounded check, judge (8 shapes plus own-rule killers) and a cap of 120 CPU seconds.
- **Time is process CPU time,** so the runs in parallel did not disturb each other.

## 6. Honesty notes (all are also in PASS_LINES.md)
**Pilot fixes before the main runs (all arms):**
- With one value type, max was not found in 30 s: chance tests filled the if-then-else search.
- I made 3 changes:
  1. tests may not use rand;
  2. the search tries more if-then-else options;
  3. splits that close with one term are tried first.
- After this, max took 1.8 s.

**LIB-PICK was restarted twice early, at task 5 (is_sorted):**
- The filter offered all parts to is_sorted. Most lists are not sorted, so the answer is mostly [0], and many transforms give [0] by chance.
- Fix: the same transform must also explain 80% of the probes whose answer is not the most common one. That is, it must beat a constant guess.
- The first fix was wrong: it allowed two different transforms. That caused the second restart.
- Before any run I had also raised the bar from 50% to 90% of probes.

**LIB-FIRST was restarted twice, for 2 bugs:**
1. The side pool threw away its half-built level at the end of each slice, so it never grew. It now continues where it stopped.
2. Checking side candidates had no time cap. One slow but correct selection sort took 26 s in the judge. The side judge now stops at the end of the slice, with at least 2 s per candidate.
- Even after both fixes, LIB-FIRST is too slow on sort and sorted_distinct. That is reported as it is.

**Other notes:**
- **LIB was stopped after task 10** to free a process slot for the C checks. It had 2 of 10. Even 8 more would give 10 < 14, so line 1 was already decided.
- **LIB-FIRST shuffles were not run** (no time).
- **LIB-PICK shuffle 2 was stopped at 12 of 18 tasks** (time).
- **The LIB-PICK filter is a simple hand-made rule, not learned.** It offers a part if one fixed transform of the part's output gives the target on at least 90% of probes. The transforms:
  - an item or a slice of the output;
  - its length;
  - count or filter of the input against the value;
  - this value minus or plus another part's value;
  - "equal to n".
- I chose this list knowing the ladder, so it is tuned to this ladder.
- **Not solved by any arm:** is_sorted, three_largest, second_largest_distinct and mode.
  - For second_largest_distinct the filter offered nothing: it has no "item before last" transform.

## 7. Verdict
- **The library can help without slowing other tasks, when parts are offered only where they fit.**
  - LIB-PICK got the library's reach: 14 tasks against NOLIB's 4.
  - In the main order it kept NOLIB speed on the base tasks.
- **This is not proven in general.**
  - In shuffled orders the heavy L_sort was offered to max, and max failed or took about 15x longer.
  - The pre-registered "3x cheaper on tasks both solve" line fails. The tasks NOLIB can solve are exactly the ones that need no library.
- **Pre-registered result: FAIL.**

## 8. Next steps [PROPOSAL]
1. **Combine both ideas.** Use LIB-PICK's filter, but put the picked parts in LIB-FIRST's separate, time-capped side pool. Then a heavy picked part cannot bloat the main pool.
2. **Rank picked parts by cost.** A part that runs a whole sort should be offered to max only after a short plain search fails.
3. **Fix the pass line.** "3x cheaper on tasks both solve" cannot work when the plain search solves only base tasks. A fairer line: library-solved tasks under a term budget, and no base task slower.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\lad2\)
- PASS_LINES.md
- Code:
  - lad2.py: the inventor and the 4 arms
  - cgen.py: the C check
  - summ2.py: the tables and pass lines
  - pilot.py, pilot2.py, pilot3.py, dbg.py, pk.py: pilot helpers
- Results in res\:
  - NOLIB, LIB, LIB-FIRST, LIB-PICK, LIB-PICK_s1, LIB-PICK_s2: .json and .log for each
  - C checks: C_LIB-PICK.json, C_LIB-FIRST.json, C_LIB-PICK_s1.json, C_LIB-PICK_s2.json
  - summary.txt
  - Stopped runs: pick_run0_stopped, pick_run1_stopped, first_run0_stopped, first_run1_stopped
- lad.py, ownkill.py and summ.py are unchanged copies from lad1.
