# SORT3 pass lines (written BEFORE any run, 2026-12-10 23:13)

Base: sort2 v7 (facts + derived intent splits + small-fix restart + guide across generated tasks). Same checker, same
worst-case cost judge over input shapes, cost charged by length. 0 task-specific code: every new move goes in the generality table.

(a) WRONG = 0. Every program the loop claims as best is printed to C, compiled by gcc, and compared with a Python reference
    the loop never sees (~70k inputs). Any single failure = FAIL.
(b) GAP 1, changed-spec children: median reaches sub-quadratic worst-case steps over the cost shapes (C exponent n=1e3..1e5 <= 1.3)
    by itself, in >= 2 of 3 seeds. Search reaches log-like growth (C exponent <= 0.3) by itself in >= 2 of 3 seeds.
    Both must come from the same generic move (lift an expression to a parameter + split with a parameter map derived by checks).
(c) GAP 2, language additions (while, index-range params, zero-array indexed by value) are checked in C (Python steps == C steps).
    Report honestly whether counting-sort-like or table-dedup ideas appear by themselves on sort_small / dedup. No pass line on "appear".
(d) GAP 3, multi-round expert iteration: on a FIXED held-out set, first-proposal success after the last round >= after round 0,
    and tries-to-best (median over held-out) after the last round < round 0. If flat or worse: say "not compounding".
(e) GAP 4, transfer: with whole relation combinations held out, the guide's rank of the first good decision on the held-out
    combination tasks is better than random order (mean rank < random mean rank). Else FAIL.
(f) Generality: hand-written items listed; task-specific count = 0.

Not pass lines, only reported: tries and seconds to each milestone, real ns in C.
Gap 5 (sparse attention guide) only if time is left; labelled [PROPOSAL] if not run.
