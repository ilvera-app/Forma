# TASTE-EFF pass lines. Written 2026-12-07 BEFORE any profiler result. Read before writing: BRIEF, TASTE_DEF, m1/MATH, t1/t2/pd/pl/night2-a reports.
All designs are PROPOSALS until a line is met. "Class" = coarse growth class: C (constant), L (log), N (linear or n log n, merged on purpose:
the two cannot be told apart by timing at these sizes), Q (quadratic or worse polynomial), E (exponential). Order C < L < N < Q < E.

## Part 1 PROFILER (controls first)
A set of 30 synthetic functions with KNOWN class written by me (8 constant-time dummies incl. fixed 1000-step loop and one that ignores its input,
3 log, 7 linear/n log n incl. sort, indexOf, join, 8 quadratic incl. nested loop, repeated indexOf in a loop, array copy in a loop, 2 exponential).
S1 false positives: 0 of the 8 constant-time dummies may be classed above C, in BOTH modes (calibrated wall-clock, and step counter). Hard line.
S2 accuracy: >= 85% of the 30 get exactly the right coarse class in the main mode (step counter for pure code; wall-clock for the rest).
S3 shuffled-sizes control: shuffle which timing goes with which size (200 times per function). For linear/quadratic functions the real class must
   survive in <= 10% of shuffles (otherwise the fit finds growth in noise).
S4 determinism: step counts identical on two runs, 100%. Wall-clock repeat: same class on two independent runs for >= 90% of the synthetic functions.
S5 step counter vs wall-clock agree (coarse class) on >= 80% of the real functions where both work.
A function is "profilable" only if it runs without throwing on the generated input of the chosen kind at the smallest size; others are reported as skipped, never as C.

## Part 2 REAL TWINS
Twin = same group (night2/a hand-named, t1 members), different package family, IDENTICAL result on EVERY input of the 8 original probe domains (1252 inputs)
AND the pd edge battery (954 inputs), two clean runs agreeing (errors count as equal when both throw). No 85% fuzz.
D1 data: >= 10 twin groups (same job) with >= 2 profilable members each, else the test is thin (say so).
F1 report: number of groups holding members of different coarse classes; and of all twin pairs. No pass line: it is a fact, not a claim. "Rare" is allowed to be the answer.
F2 hand check of 20 profiler-found differences (or all if fewer): read code, re-time at 2x larger n. Line: >= 16 of 20 are real (true asymptotic difference, not noise, not different input kind).
F3 refactor rewrites: pairs from pl (old vs new version, identical on everything tried): same profile, same lines, reported separately.

## Part 3 EXACT WORLDS (cost axis: tree ops, depth, DAG count)
B1 boolean: 20 classic functions on 3-4 variables, ops and/or/xor/not (each op costs 1, leaves free). Exact front of (tree ops, depth, DAG ops):
   tree-min and depth-min by exact DP; DAG circuits by exhaustive search to a stated gate cap. Every front member verified on ALL rows (no sample).
B2 control: the textbook form (written by me before the search) must be weakly dominated by some front point for 20/20, else my search or my cost is wrong (hard line).
B3 claim line: "engine finds a program strictly cheaper than the textbook on >= 1 axis without losing on another" is reported as a COUNT with each case checked by hand.
   Control: a shuffled-row copy of each function (same count of ones, random table) must not look "easier" than classics by more than the front shows (report only).
B4 bit tricks: the same three axes for t2 and pe programs against textbooks, judged with the pe masked-shift judge (both shift rules, widths 8/16/32/64 where generic). No new bit-trick search; if nothing is strictly cheaper, say none.

## Part 4 TASTE RULING (assumption, not a result)
R1 Before running the profiler on candidate pairs I write rulings (A better, B better, tie) from the code alone, with a plain reason, into rulings_blind.txt (hash of file recorded in rulings.sha before the run).
   The ruler is me (a model), not a human reader. Said plainly in the report.
R2 Test: for pairs where the profiler later shows different coarse classes (up to 30), agreement of "asymptotically better" with my ruling. Reported as an agreement count with a 95% interval. Reference line 80%; a value under it is a FAIL of the idea "efficiency axis = what readers call better", not rounded up. Ties count as disagree.
