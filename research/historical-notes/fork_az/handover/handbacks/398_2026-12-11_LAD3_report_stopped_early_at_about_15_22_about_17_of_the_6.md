time: 2026-12-11T14:22:07.221Z
source: agent-a81b9ecc3f2ca6459.jsonl
(helper output, saved verbatim; not owner text)

LAD3 report (stopped early at about 15:22, about 17 of the 60 minutes, because I was told to hand back now). **There is no PASS/FAIL yet.** Most runs are still going and the C checks have not run, so this is a status report.

Folder: C:\Users\ilver\Desktop\AI\fork_az\guided\lad3\

**What I built [PROPOSAL test]**
- lad3.py is lad2.py with one new arm, PSC. The main pool, solver, probes, judge and 120 CPU-s cap are unchanged.
  - **PICK:** lad2's hand filter chooses parts.
  - **SIDE:** picked parts go only into a separate, time-capped side pool. The main pool is exactly the NOLIB pool. If nothing is picked, there is no side pool.
  - **COST:** each part's cost is how its step count grows, measured at n = 128 vs 1024. Linear parts measured 0.94 to 0.98. Sort-based parts measured 1.15 to 1.24. Parts above 1.08 are "heavy" and are offered only after plain search rounds 0 to 2 fail (about 1.5 to 3 CPU s).
  - **REVISIT:** after the full pass, unsolved tasks whose offered parts changed are retried once, with a 60 s cap, for at most 2 passes. So PSC = pass 1 of the same run.
  - This differs from the brief's "after each newly solved task". It is written in PASS_LINES.md.
- PASS_LINES.md was written at 15:10, before any real run. A 100 s crash test ran right after it; its results were thrown away.
- Orders are fixed: random.Random(k).shuffle for k = 1 to 4. k = 1 and 2 are lad2's shuffles.
- NOLIB and lad2 LIB-PICK (main, s1, s2) are reused, copied into res\ as NOLIB.* and LADPICK*.*.

**Item 4: grammar filter (size up to 3, same ops as the pool)**
I compared it with the hand filter on lad2's library before running.
- It loses the picks for count_max, all_distinct, median, third_smallest, three_smallest, three_largest and count_below_median. These need transforms of size 4 to 5, for example "item (n-1)//2".
- It also offers many unneeded parts to second_smallest, by chance hits like "item at index V_count_max".
- So the main arm keeps the hand filter. A grammar-filter arm (PSCG, main order) is queued.

**Results so far (CPU seconds; finished tasks only)**
- **Main order, PSC pass 1:** 14 of 17 tasks done are solved; mode failed; revisits had started.
  - Base tasks at NOLIB speed: max 2.3 (NOLIB 2.2), min 1.6 (1.5), sort 4.0 (3.9), sorted_distinct 3.2 (3.0).
  - Faster than lad2: median 8.7 s (lad2 45.8 s), second_smallest 10.0, third_smallest 12.0, max_minus_median 7.5, count_below_median 9.3.
  - Slower than lad2 (the price of holding parts back): count_distinct 5.8 (lad2 0.3), all_distinct 7.6 (0.3).
  - three_smallest was solved once in 74.5 s (lad2 9.5 s) and failed once at the cap. I cannot tell which run each line came from.
- **Shuffle 1 (lad2 got 8/18 here and max failed):** 7 solved of 11 done. max solved in 2.45 s and 2.42 s: the heavy L_sort was held back. sorted_distinct 3.1 to 3.5 s. Several later tasks were solved, such as count_max, max_minus_median, count_below_median, third_smallest, median.
- **Shuffle 2 (lad2 got 3/12):** 3 solved of 8 done. count_distinct failed when it came before sorted_distinct; that is what revisit is for.
- No base task has been slower than max(2x NOLIB, 5 s) so far in any finished task.
- 0 leaks so far.

**Still running when I stopped:** PSC main (revisit), PSC_s1 and PSC_s2. queue.sh will start PSC_s3, PSC_s4 and then PSCG main as slots free, at most 3 at a time, BelowNormal priority.
- They keep running after this hand-back, and nobody is watching them.
- All are my project processes. Stopping them is allowed.

**To finish (main or a new agent):**
1. When each log in res\ has a DONE line, run `python cgen.py PSC PSC_s1 PSC_s2 PSC_s3 PSC_s4` in lad3\ for the C check. Also `python cgen.py LADPICK` if C_LADPICK is wanted: lad2's C_LIB-PICK*.json files were not copied over under that name.
2. Then run `python summ3.py`. It prints per-order and per-task tables, base-task checks, reuse, leaks, filter differences and orders passed per arm.
   - Note: summ3's reuse counts each use, so L_sort×3 counts 3.

**Early picture, not final:** SIDE + COST fixed the shuffle problem for base tasks (max 2.4 s instead of failing or 34.8 s). Main-order reach is equal to lad2's 14. Whether 4 of 5 orders reach 12/18 is not known yet.

**Not done:** LIB-PICK runs for s3, s4 and the rest of s2. MASTER.md has only the start line, so a final line is needed.

**Files:** lad3.py, cgen.py, summ3.py, filtdiff.py (item-4 look before the runs), queue.sh, PASS_LINES.md, res\ (logs and json).
