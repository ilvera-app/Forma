# core1_fix pass lines (written 2026-11-22 BEFORE any result was seen, before the dev run finished; not to be changed afterwards)

Final runs (dev runs use seed 1 only):
- `CAP=400000 SMAX=8 sh run.sh final2 60 2 15`  (the SAME 180 hidden programs as core1's final run, seed 2)
- `CAP=400000 SMAX=8 sh run.sh final3 60 3 15`  (fresh seed 3, never looked at before)

"Right" = equal to the hidden program on 2,000 fresh random inputs (same inputs as core1) AND on an independent judge edge set
(edges_judge.ts, written separately from edges_q1.ts, does not look at the program's constants). "Wrong" = built but differs on any of them.
"Wrong-of-built" = wrong / built. Baselines F1 (64 examples) and F3 (core1 CEGIS, 64 passes) are re-judged with this stricter judge.

1. Counting: built-right + built-wrong + can't = 180 for every variant and seed; 0 built programs fail their own answers (evaluator A and printed JS).
2. Same builder: on seed 2, F1 and F3 here build exactly the same program as core1's F1/64 and F3/64 for 180/180 hidden programs.
3. [hypothesis, may fail] Q3 wrong-of-built <= 1% overall on EACH final seed, and 0 wrong on small programs (3-5 parts) on each seed.
4. [hypothesis, may fail] Q3 can't is not worse than F3's can't by more than 3 points (same seed).
5. [hypothesis, may fail] Q1 wrong-of-built <= half of F3's wrong-of-built (each seed).
6. [hypothesis, may fail] Q2 wrong-of-built <= half of F3's wrong-of-built (each seed).
7. Every remaining wrong case of Q1, Q2, Q3 is printed with its first differing input and is looked at by hand in the report.
8. Both final runs together finish in under 60 minutes wall time on this PC (15 processes).
