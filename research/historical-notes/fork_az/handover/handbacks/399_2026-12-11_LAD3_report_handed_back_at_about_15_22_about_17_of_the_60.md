time: 2026-12-11T14:22:22.371Z
source: agent-a81b9ecc3f2ca6459.jsonl
(helper output, saved verbatim; not owner text)

LAD3 report (handed back at about 15:22, about 17 of the 60 minutes). **There is no PASS/FAIL yet.** Runs are still going and the C checks have not run.

Folder: C:\Users\ilver\Desktop\AI\fork_az\guided\lad3\

**What I built [PROPOSAL test]**
- lad3.py is lad2.py with one new arm, PSC. The main pool, solver, probes, judge and 120 CPU-s cap are unchanged.
  - **PICK:** lad2's hand filter chooses parts.
  - **SIDE:** picked parts go only into a separate, time-capped side pool. The main pool is exactly the NOLIB pool. If nothing is picked, there is no side pool.
  - **COST:** a part is "heavy" if its step count grows faster than the input (measured at n = 128 vs 1024). Linear parts measured 0.94 to 0.98; sort-based parts 1.15 to 1.24; the line is 1.08. Heavy parts are offered only after plain search rounds 0 to 2 fail (about 1.5 to 3 CPU s).
  - **REVISIT:** after the full pass, unsolved tasks whose offered parts changed are retried once, with a 60 s cap, for at most 2 passes. So PSC = pass 1 of the same run.
  - This differs from the brief's "after each newly solved task". It is written in PASS_LINES.md.
- PASS_LINES.md was written at 15:10, before the real runs. Its 100 s crash test was thrown away.
- Orders are fixed: random.Random(k).shuffle for k = 1 to 4. k = 1 and 2 are lad2's shuffles.
- NOLIB and lad2 LIB-PICK (main, s1, s2) are reused, copied into res\ as NOLIB.* and LADPICK*.*.

**Item 4: grammar filter (size up to 3, same ops as the pool)**
- Compared with the hand filter on lad2's library, it loses the picks for count_max, all_distinct, median, third_smallest, three_smallest, three_largest and count_below_median. These need transforms of size 4 to 5, for example "item (n-1)//2".
- It also offers many unneeded parts to second_smallest, by chance hits.
- So the main arm keeps the hand filter. A grammar-filter run (PSCG, main order) is queued.

**Results so far (CPU seconds)**
- **Main order:** 14 solved of 17 done; mode failed; revisits running.
  - Base tasks at NOLIB speed: max 2.3 (NOLIB 2.2), min 1.6 (1.5), sort 4.0 (3.9), sorted_distinct 3.2 (3.0).
  - Faster than lad2: median 8.7 s (lad2 45.8 s).
  - Slower than lad2 (the price of holding parts back): count_distinct 5.8 s (lad2 0.3), all_distinct 7.6 s (0.3).
  - three_smallest was solved once in 74.5 s (lad2 9.5 s) and failed once at the cap. I cannot tell which run each line came from.
- **Shuffle 1 (lad2 got 8/18 here and max failed):** 7 solved of 11 done. max solved in about 2.4 s because the heavy L_sort was held back.
- **Shuffle 2 (lad2 got 3/12):** 3 solved of 8 done. count_distinct failed when it came before sorted_distinct; that is what revisit is for.
- Unknown order: three_largest failed at 120 s.
- No base task has been slower than max(2x NOLIB, 5 s) so far.
- 0 leaks so far.

**Still running, and nobody is watching:** PSC main (revisit), PSC_s1 and PSC_s2. queue.sh will start PSC_s3, PSC_s4 and then PSCG as slots free, at most 3 at a time, BelowNormal priority. All are my project processes, so stopping them is allowed.

**To finish:**
1. When each res\ log has a DONE line, run `python cgen.py PSC PSC_s1 PSC_s2 PSC_s3 PSC_s4` in lad3\.
2. Then run `python summ3.py`. It prints per-order and per-task tables, the base-task check, reuse, leaks, filter differences and orders passed per arm.
3. Add a final line to MASTER.md.

**Not run:** LIB-PICK for s3, s4 and the rest of s2.

**Early picture, not final:** SIDE + COST fixed the shuffle problem for base tasks (max 2.4 s instead of failing or 34.8 s). Main-order reach equals lad2's 14. Whether 4 of 5 orders reach 12/18 is not known yet.

**Files:** lad3.py, cgen.py, summ3.py, filtdiff.py, queue.sh, PASS_LINES.md, res\
