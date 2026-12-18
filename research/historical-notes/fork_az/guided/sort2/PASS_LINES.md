# SORT2 pass lines (written BEFORE any run, 2026-12-10 21:40)

Setup: same start program (buggy, slow bubble sort), same budget of candidate evaluations ("iterations") per run, 5 seeds per version.
Versions: v0 random mutation + checker; v1 + facts/counterexamples; v2 + intent splits with contracts; v3 + learned intuition; v4 + self-defined operations.

"Accepted correct" = passes the in-loop exact check: ALL arrays of length 0..5 with values 0..len-1 (3,413 inputs, every order and every tie pattern up to n=5) + 600 random arrays up to n=64 + sorted / reversed / all-equal arrays.
Independent final check (different code, Python sorted() as reference): 20,000 fresh random arrays n=0..300 + exhaustive n<=6 + 5 big arrays n=10^5 (where time allows).

(a) WRONG = 0: no program the loop accepted as correct fails the independent final check. Any single failure = FAIL.
(b) Some version reaches an accepted-correct sort from the buggy start, by itself, in at least 3 of 5 seeds.
(c) Some version reaches sub-quadratic growth by itself: fitted exponent of operation count on random inputs, n = 1,000..100,000 (or 256..4,096 if 10^5 is too slow in Python), clearly below 2 (<= 1.5), in at least 1 seed. If none does, say so plainly.
(d) The best version beats v0 at equal budget: better median final cost over 5 seeds (or more seeds correct), and the gap is not inside seed noise (all-or-nothing counts, or median outside v0's min..max range).
(e) Generality: every hand-written move/operation is listed in a table and marked generic or sort-specific; sort-specific count = 0. The same code (no change) runs on at least one other spec task (remove duplicates keeping order, and/or k smallest), results reported honestly whatever they are.

Not a pass line, reported only: real time in ns (C print) and iterations / seconds to each milestone.
