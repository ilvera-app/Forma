# LAD1 pass lines (written 13:20, before any run) [PROPOSAL test]

Question: does invention compound? Each solved law goes back into the pool as a new part.

## Setup (fixed before running)
- New self-contained inventor `lad.py`, same idea as inv3 gen.py: bottom-up terms by size, merged by probe values,
  recursive call F(L) only on a shorter list, solver shapes (direct, concat by prefix, if-chain depth 2),
  schedule round r: size cap 5+r, width 2^r. Small inputs (length <= 4) go to the slow spec (as in inv3).
- Parts: numbers 0, 1, n, len(L), x//2, x+y, x-y; items at(L,i); lists a, [], [v], [i], take(L,i), drop(L,i),
  filter(x op v, L), F(L); tests i<j, v op w.
  (Changes vs gen.py, generic: at(L,i) on any list instead of a[i]; take/drop instead of head; [i] for number outputs;
  per-call common-subexpression sharing in the evaluator, like any compiler.)
- Each task = a slow, correct, all-pairs reference (growth 2.0 by construction). Input = one int list, output = a list.
- Ladder, fixed order (1..12): max, min, range(max-min), is_sorted, sort, sorted_distinct, count_distinct,
  median(lower), third_smallest, three_smallest, second_largest_distinct, mode(smallest most frequent).
- Accept = passes probes + bounded check (all length-5 lists over 0..3, 600 random lists length 6..12, edge lists)
  + growth judge: step counting, n = 128 and 2048, worst of 8 shapes (sorted, reversed, all equal, random
  + the 4 inv3 killer shapes), worst growth <= 2.0 - 0.3 = 1.7, and right answers on all judge inputs.
- First accepted law stops the task. Measured: wall time and terms built to it.
- Arms: LIB (each solved law becomes a part lib_k(L); plus Stitch-style: after each solve, the subterm (size >= 3,
  no F) that appears in the most solved laws (at least 2), with `a` replaced by an argument, becomes a part),
  NOLIB (no added parts), SHUF (LIB, task order shuffled with Random(1)).
- Cap per task: **120 s** (not 600 s: 12 tasks x 3 arms must fit the 60 min budget; same cap for every arm).
- Library parts are evaluated by running their own accepted law (never the reference), so a part cannot leak a
  better answer than the law it came from.

## Pilot changes (13:30-13:40, before the main runs, same for all arms)
- Growth judge aborts a run once its steps prove growth > 1.7 (step budget), so slow laws do not hang the run.
- take/drop cost 1 step (a slice is a view, as in C with pointer+length); filter and concat still cost their length.
  Reason: with copy cost, the plain linear "max = compare a[0] with F(drop(a,1))" was judged quadratic.
- Pilot result (NOLIB, 40 s): max solved in 0.2 s, sort solved in 1.3 s (pivot a[n//4], survives the killers),
  is_sorted not solved in 40 s.

- 13:44 restart: run 1 (res/run1_nocap) did not enforce the 120 s cap inside the solver (one task ran 10+ min).
  Fixed: hard deadline checks in pool growth and solver. Nothing else changed. Run 2 is the measured run.

## PASS (all must hold)
1. LIB solves more ladder tasks than NOLIB.
2. On tasks both solve, at least 3 later tasks are at least 3x cheaper in LIB than NOLIB (terms built to the first law).
3. 0 wrong in C: every accepted law printed to C, compiled with gcc, run on >= 20,000 fresh inputs vs the reference.

## Also reported
- Per task: solved, time, terms, library parts used in the winning law (reuse count).
- Cheat audit: before task k is solved, no library part has task k's behaviour on its probes.
- Order effect: SHUF vs LIB.
