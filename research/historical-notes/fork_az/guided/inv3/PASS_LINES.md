# INV3 pass lines (written before any run, 12:40)

Code copied from guided/inv2 (inv2 untouched). Oracle, lifting variants (psplit), bounded check (disc.bounded_set +
disc.confirm) and C check (final.correctness) are unchanged. New code: gen.py (one generic pool + schedule).

Targets: sort (n log n), median (linear select), search (binary, log). Judge = C growth judge: steps at n=512,2048,8192,
worst shape; "improving" = worst growth <= slow program growth - 0.3 (same rule as inv2). Then 0 wrong in final.correctness.
Target met = sort worst <= 1.25, median worst <= 1.15, search worst <= 0.35, each with 0 wrong.

ONE schedule for all tasks (no per-task setting): round r = 0,1,2,...: term size cap S = 5 + r, width W = 2^r
(W = beam of the cat solver, beam of the if-chain solver, and terms per side for the 1-split if).
In each round all lift variants are tried. After each round, every new checked law goes to the C judge.
Stop at the first round with an improving law that meets nothing more (the judge picks lowest growth), or at the time cap
(same cap for all tasks, 900 s of search).

1. AUTO WIDTH. PASS = all 3 targets met with this one schedule and no per-task setting.
2. GENERIC RECURSIVE CALL. F takes ANY list term (non-recursive) from the pool and ANY number terms from the pool, for
   any number of parameters; only limit = the same size cap S for all terms. The recursion must shrink the generic measure
   (as before). Report what is found and the cost (terms built, seconds).
3. NUMBER POOL WITHOUT TARGET DEPTH. Numbers are built by plain bottom-up enumeration by size (atoms p_j, 0, 1, n;
   len(L), x//2, x+y, x-y), fingerprint-merged, no hand-picked forms. Same in 1 and 2 (they are one run).
   Report whether quickselect and binary search are still found.
4. MIDDLE BASELINE. Same pool code with fingerprint merging, but cat and if are plain grammar parts enumerated by size;
   no solver shapes; same time cap. Report what it finds vs the solver run.
5. ADVERSARIAL INPUT. Add "middle-pivot killer" shapes to the growth judge (input built so that each middle pivot
   n//2-1, n//2, n//2+1, (n+1)//2 is the smallest of its sub-list). Rejudge the picked sort / median laws.
   Report whether "linear" (median) and "n log n" (sort) survive. Prediction: they do not; that is still reported as FAIL.

Every change after seeing a result is marked [POST-HOC]. Any FAIL is reported as FAIL.
