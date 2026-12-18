# INV1 pass lines (written 11:30, before any run)

Test [PROPOSAL]: discover moves by enumeration + fingerprint + exact check (Ruler/Enumo style), from PRIMITIVES only.

Primitives (generic list/number parts, no task skeleton):
- lists: a, [], [v], filter(x OP v, L), L ++ L, head(L), F(L, ints...) (a call of the function being improved)
- items v: L[i] for an int term i
- ints: params, 0, 1, len(L), i//2, i+j, i-j, i+1
- tests: if(i < j, X, Y), if(v OP v, X, Y)
Nothing in the grammar says "quicksort", "quickselect" or "binary search". The size bound and the base case (n <= 4 uses the old program) are hand constants.

Pipeline:
- A. Task-free rules: enumerate terms without F, fingerprint on probe lists, confirm each equality by a bounded exhaustive check, keep a minimal set (drop a rule if smaller rules already prove it by rewriting).
- B. Laws (moves): for TRAINING behaviours (tasks4 tasks NOT in the 7-suite behaviours where possible), enumerate terms with F on smaller inputs; a term equal to F on all probes = candidate law; confirm by exhaustive check; abstract F to a hole = a move.
- C. Suite: 7 tasks (sort, dedup, ksmall, median, search, sort_small, sort_nearly) + sort4's 5 targets. Try ONLY discovered moves, then accept with the sort4 cost judge (cheaper AND exponent >= 0.3 lower) + verify set. C check with gcc.

PASS lines:
1. P1: >= 20 confirmed task-free rules, minimal set reported with 10 examples. 
2. P2 (main): with discovered moves only, reach >= 2 of 3 targets: O(n log n) sort, linear select (median), log search.
3. P3: no discovered move is textually equal to a sort4 hand skeleton (the moves are terms; I diff them against the sort4 move descriptions/structures), and every move was found on a behaviour other than the suite task it later solves, OR it is reported as "found on the task itself" (not counted as transfer).
4. P4: 0 wrong in C for every accepted program.
5. P5: tries to reach a target with discovered moves <= sort4's size-order tries on the same target (sort4: quicksort 65, quickselect 311, binary search 263), and < random order over the same candidate pool.
6. P6 (honesty): report the raw enumeration sizes (terms built, distinct fingerprints) so the reader can see whether the space is large only because of enumeration.

FAIL any of these = reported as FAIL, no rewording.
