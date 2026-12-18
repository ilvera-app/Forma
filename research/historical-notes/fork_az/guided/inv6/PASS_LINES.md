# INV6 pass lines (written 14:55, before any run)

Code copied from guided/inv5 (inv5 untouched). New: sub6.py (fill-ability test choice + caches), gen6.py (gen5 using sub6),
tasks6.py (4 unseen tasks, registered only, no design use), wd6.ps1 (watchdog 40 s on inv6\cbuild C programs).

ONE schedule for every task (same as inv3-inv5): round r: size cap S = 5 + r, width W = 2^r. Flags SUB=1 RAND=1 FIND=1.
Cap 600 s per task (budget: my 60 minutes; any cut is reported).

Goal 1 FILL-ABILITY TEST CHOICE (generic, same settings for every task, fixed now):
- "Fillers": besides pool terms, build candidate branch fillers once per variant per round and record on WHICH probes
  each is correct (its mask):
  (i)  slot: F(L, x) / take(L, x), L any pool list, x any pool number term; mask = probes where x gives the wanted output.
  (ii) cat: first piece F(L1, x1)/take(L1, x1) giving the LONGEST prefix (top W first pieces by total prefix, top 2 x1),
       second piece = slot (L2, x2) or pool term equal to the rest. mask = probes where both are right.
  Up to 3 masks kept per (piece, piece) pair. Time guard 15 s per variant per round for building fillers.
- Fillers join the pool terms as "known correct on mask" covers. A test (if) side counts as fillable if a pool term or
  a filler covers it.
- Test ranking at each if level: (1) true side fillable, (2) else side fillable: directly covered, or (for the first
  level) solvable by one more test with both sides fillable (checked for the top 8W options), then most probes, then
  smallest test. Open-branch (HOLE) options as in inv5, after these.
PASS = ksmall found, worst growth <= 1.91 - 0.3 = 1.61, 0 wrong in the C check; AND sort, median, search still found
(improving law, 0 wrong).

Goal 2 SPEED:
- the oracle scan (all outputs of F(L, q) / take(L, q) for q = 0..len(L) on a probe) is cached by (part, list value,
  fixed numbers, probe), across all sub-goals, all rounds of the same variant;
- successful sub-goal fills are cached across rounds of the same variant.
PASS = search found in <= 200 s total (inv5: 879 s).

Goal 3 UNSEEN TASKS (chosen now, never used in design; same code, no settings changed):
- merge: input = two sorted halves (first n//2 sorted, rest sorted), output = all sorted. Slow start = selection sort.
- dedup_sorted: input sorted, output = distinct values in order. Slow start = O(n^2) dedup.
- topk_large: the 5 largest, largest first. Slow start = selection sort descending + take first 5.
- count_less: input a[0]=x, rest sorted; output [number of rest items < x]. Slow start = linear count.
Report: found or not, worst growth (slow growth for comparison), wrong count in the C check. No pass line per task
(this is a measurement); a task "found" = improving law (worst <= slow - 0.3) with 0 wrong.

Every change after seeing a result is marked [POST-HOC]. Any FAIL is reported as FAIL.
