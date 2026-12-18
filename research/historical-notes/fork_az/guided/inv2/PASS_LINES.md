# INV2 pass lines (written before any run, 12:15)

Code copied from guided/inv1 (inv1 untouched). Same grammar, same oracle, same bounded check, same C check (final.py).

T1. COST JUDGE THAT SEES GROWTH (generic, every task).
  - Search keeps ALL laws that pass the bounded check (no stop at the first accepted one).
  - Each law is compiled to C and run at n = 512, 2048, 8192 on 4 shapes: sorted, reversed, all equal, random.
    C growth = log(steps(8192)/steps(512)) / log(16), worst shape. Pick the law with the lowest growth.
  - Rerun median (quickselect), sort, ksmall.
  - PASS = median picked law has C growth <= 1.15 AND 0 wrong in the C check (final.correctness, ~70k inputs).
  - Sort: report growth (n log n expected ~1.05-1.2). ksmall: report honestly (inv1: no law).

T2. BINARY SEARCH (search / existsA_eq).
  - Additions (generic): (a) after the bounded check, a filter that measures by running how much work the
    recursive call keeps (shrink factor, worst case, on big inputs); (b) probes with long runs of equal values and
    big sorted arrays; (c) midpoint term (p0+p1)//2 is already in the grammar.
  - PASS = a law that passes the bounded check and has C growth <= 0.35 (log-like) with 0 wrong in C. Else FAIL.

T3. PLAIN SEARCH BASELINE (CGO 2025 bar).
  - Same grammar, same probe check + bounded check, NO fingerprint merging, NO solver shapes (no cat-by-prefix, no
    decision list): plain enumeration of whole terms in size order (= uniform-cost / A* with h = 0), equal time budget
    per target (300 s).
  - Report: found quicksort? found quickselect? time / terms tried; if not found, the size of the target term and the
    number of terms up to that size (counted or extrapolated, marked as such).

T4. AUDIT.
  - List which grammar parts were chosen knowing the targets.
  - Remove filter-with-pivot as one part: replace filt(op, a[i], L) by a generic filter with a predicate term
    built from the bool grammar over a bound item x (cmpv(op, u, w), u,w in items + x). Rerun sort.
  - PASS = quicksort still found (bounded check + 0 wrong in C).

Any FAIL is reported as FAIL. Every change made after seeing results is marked [POST-HOC].
