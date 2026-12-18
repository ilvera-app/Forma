# SORT4 pass lines (written 23:46, before any run)

Setup: the shaped moves of sort3 (3-way split, pval, prange, group-by table) are REMOVED.
Only tiny primitives exist: pick an item (by index or computed), partition by a predicate, lift a number to a
parameter, a test that picks a child, recurse with a derived parameter, combine (concat / select one / len),
a value-indexed table and a loop. Moves are COMPOSED from these by search; every composed move is checked by
contract derivation (old slow correct program = oracle) and must be cheaper on the worst-case cost judge.

(a) 0 wrong: C check (gcc, reference never seen by the loop) on the claimed best programs: 0 wrong.
(b) Rediscovery from primitives, budget 600 move-tries, >= 2 of 3 random enumeration orders each:
    sort n log n (3-way-like), median sub-quadratic (quickselect-like), search log n (binary-search-like),
    sort_small linear (counting-like). Report tries.
(c) Reuse: >= 3 tasks are solved by a move that was invented on a DIFFERENT task.
(d) Compounding over >= 5 rounds (full system): held-out reach in the last 2 rounds >= round 1, AND mean tries per
    new task in the last 2 rounds < round 1, AND full beats each baseline (no invention, frozen library, no guide)
    on tries or reach in the last 2 rounds.
(e) Learned guide over the growing set: on held-out tasks, mean tries to first success with guide < without guide.
(f) 1-item direction fact: descending rank tasks are solved with no more tries than ascending ones (mean).
(g) Task-specific items in the system = 0 (generality table, hand items marked).

Anything changed after a run is marked [POST-HOC]. Untested ideas are [PROPOSAL].
