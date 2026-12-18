time: 2026-12-11T14:23:08.653Z
source: agent-a81b9ecc3f2ca6459.jsonl
(helper output, saved verbatim; not owner text)

LAD3 report (about 15:23). **There is no PASS/FAIL yet.** The main order is done; the other orders are still running; the C checks have not run.

Folder: C:\Users\ilver\Desktop\AI\fork_az\guided\lad3\

**What I built [PROPOSAL test]**
- lad3.py is lad2.py with one new arm, PSC. The main pool, solver, judge and 120 CPU-s cap are unchanged.
  - **PICK:** lad2's hand filter chooses parts.
  - **SIDE:** picked parts go only into a separate, time-capped side pool. The main pool is exactly the NOLIB pool.
  - **COST:** a part is "heavy" if its step count grows faster than the input (n = 128 vs 1024). Linear parts measured 0.94 to 0.98; sort-based parts 1.15 to 1.24; the line is 1.08. Heavy parts are offered only after 3 plain search rounds fail (about 1.5 to 3 s).
  - **REVISIT:** after the full pass, unsolved tasks whose offered parts changed are retried once, with a 60 s cap. So PSC = pass 1 of the same run.
  - This differs from the brief's "after each newly solved task". It is written in PASS_LINES.md.
- PASS_LINES.md was written at 15:10, before the real runs.
- Orders: random.Random(k).shuffle for k = 1 to 4.
- NOLIB and lad2 LIB-PICK (main, s1, s2) are reused.

**Item 4: grammar filter (size up to 3)**
- It loses the picks for count_max, all_distinct, median, third_smallest, three_smallest, three_largest and count_below_median. These need size 4 to 5 transforms.
- It also offers many unneeded parts to second_smallest, by chance hits.
- So the main arm keeps the hand filter. PSCG (grammar filter, main order) is queued.

**Main order: finished. 14 of 18 solved** (same as lad2 LIB-PICK; NOLIB solved 4).
- **Base tasks at NOLIB speed:** max 2.3 (NOLIB 2.2), min 1.6 (1.5), sort 4.0 (3.9), sorted_distinct 3.2 (3.0).
- median 8.7 s (lad2 45.8 s).
- count_distinct 5.8 s and all_distinct 7.6 s (lad2: 0.3 s each).
- Not solved: is_sorted (the retry with L_sort also failed, at 60 s) and mode. I did not confirm the other 2 unsolved tasks from the tables; summ3.py will show them.

**Shuffles, still running**
- **s1 (lad2: 8/18, max failed):** 7 solved of 11 done. max solved in about 2.4 s because L_sort was held back.
- **s2 (lad2: 3/12):** 3 solved of 8 done.
- **s3, s4 and PSCG** start through queue.sh as slots free.
- Also seen: three_smallest was solved once in 74.5 s and failed once at the cap; three_largest failed at 120 s. I cannot tell which run these came from.
- No base task has been slower than max(2x NOLIB, 5 s) so far.
- 0 leaks so far.

**Nobody is watching these runs:** at most 3 processes, BelowNormal priority. All are my project processes, so stopping them is allowed.

**To finish:**
1. When each res\ log has a DONE line, run `python cgen.py PSC PSC_s1 PSC_s2 PSC_s3 PSC_s4` in lad3\.
2. Then run `python summ3.py` for the tables and the PASS check.
3. Add a final line to MASTER.md.

**Not run:** LIB-PICK for s3, s4 and the rest of s2.

**Files:** lad3.py, cgen.py, summ3.py, filtdiff.py, queue.sh, PASS_LINES.md, res\
