# LAD3 pass lines (written 15:10, before any run of the new arms; a 100 s smoke pilot (cap 6 s, order s4) ran 15:09-15:11 only to catch crashes, results discarded) [PROPOSAL test]

Goal: library reuse that does not depend on task ORDER and never slows base tasks.

## Setup (fixed now)
- Code: lad3.py = lad2.py (unchanged inventor, main pool, solver, probes, checks, judge with own-rule killer, CPU-time cap
  120 CPU s per task) plus the new arm below. cgen.py = lad2 C check (imports lad3).
- Ladder: the same 18 tasks. Orders: main (lad2 order) and random.Random(k).shuffle for k = 1, 2, 3, 4 (fixed now;
  k = 1, 2 are the same orders as lad2's shuffles):
  - s1: second_smallest, sort, count_below_median, mode, median, max, max_minus_median, second_largest_distinct, count_max,
    sorted_distinct, third_smallest, three_largest, three_smallest, count_distinct, min, all_distinct, range, is_sorted
  - s2: second_largest_distinct, three_smallest, count_distinct, mode, sorted_distinct, max, all_distinct, count_max, median,
    is_sorted, second_smallest, third_smallest, max_minus_median, three_largest, sort, count_below_median, range, min
  - s3: all_distinct, count_max, sorted_distinct, sort, max_minus_median, count_below_median, range, three_smallest, max, min,
    three_largest, second_smallest, mode, median, second_largest_distinct, third_smallest, is_sorted, count_distinct
  - s4: three_smallest, max_minus_median, sort, count_below_median, all_distinct, second_largest_distinct, is_sorted,
    three_largest, max, second_smallest, min, range, mode, sorted_distinct, third_smallest, count_max, median, count_distinct

## Arms
- NOLIB: lad2 run reused (same code path; order does not matter for it). Base tasks = tasks NOLIB solves
  (max 2.23 s, min 1.50 s, sort 3.92 s, sorted_distinct 3.0 s).
- LIB-PICK: lad2 runs reused for main, s1, s2 (s2 was stopped at 12/18 in lad2). s3, s4 (and s2 complete) only if a
  process slot is free; otherwise reported as not run.
- PSC = PICK + SIDE + COST:
  1. PICK: lad2's LIB-PICK filter (same hand list, 90% + 80%-of-uncommon rule) chooses parts for the task.
  2. SIDE: picked parts go ONLY into a separate side pool (generic parts + picked parts); the main pool is exactly the
     NOLIB pool. Each round r: side slice first (CPU 0.3 s + 1.0 x the last main round), side pool size cap 5 + r,
     resumable growth, side candidate judge stops at the slice end (at least 2 CPU s), as in lad2's LIB-FIRST.
     If nothing is picked there is no side pool at all (task runs exactly as NOLIB).
  3. COST: every part's cost = exponent e of its counted steps per call, n = 128 vs 1024, random inputs (measured once
     when the part is added; not counted in task time). Heavy = e > 1.08 (more than linear; e.g. sort-based parts).
     Light picked parts are in the side pool from round 0. Heavy picked parts are added (side pool rebuilt) only after
     main rounds 0-2 (the short plain search, pool size 7) failed; after that the side slice is 0.3 s + 2.0 x last main.
- PSC+REVISIT: the same run continued. After the full pass over the order, every unsolved task whose offered (picked)
  parts changed since its last try is retried once with the grown library (cap 60 CPU s per retry). Repeat once more
  if any retry solved something (at most 2 revisit passes). So the PSC arm = pass 1 of the same run, exactly.
  Note: the brief said "after each newly solved task"; I retry after the pass instead so one run gives both arms.
  Same effect on the order problem (a task tried before its part existed is tried again once the part exists).
- Item 4 (grammar filter): gpick = transforms are all terms of size <= 3 built with the pool's own operations
  (len, x//2, +, -, item, [x], take, drop, filter with 6 tests) over leaves {X = the part's output, a, n, 0, 1,
  Y = another one-value part}; a one-value result v is compared as [v]. Same 90% / 80%-uncommon rule.
  Both filters' picks are logged for every task in every run (report: the difference).
  A pre-run look on the lad2 library showed size 3 loses count_max, all_distinct, median, third/three_smallest,
  count_below_median picks (they need size 4-5 transforms, e.g. item (n-1)//2). So the main PSC arm keeps the hand
  filter (to isolate SIDE/COST/REVISIT), and PSCG (same as PSC+REVISIT but grammar filter) is run on the main order
  only if a slot is free. This is reported as the item-4 difference.

## PASS (all must hold)
In at least 4 of the 5 orders, for the best new arm (PSC or PSC+REVISIT, judged per arm; the best arm must meet
all lines in the same 4 orders):
1. solves at least 12 of 18 tasks (each task within its CPU cap: 120 s in pass 1, 60 s per retry);
2. no base task (max, min, sort, sorted_distinct) slower than max(2 x NOLIB CPU s, 5 s); a base task not solved = slower;
3. 0 wrong in C: every accepted law compiled with gcc and run on the fresh inputs of lad2's cgen (70,082) vs the Python
   reference.
Also reported: per order and per task, CPU s and terms, reuse counts (parts used in winning laws), leaks (a part that
gives the task's answers on the probes before the task is solved), and post-hoc marks.

## Changes after this file was written (each with time)
- 15:11 PSC main, s1, s2 started (3 processes).
