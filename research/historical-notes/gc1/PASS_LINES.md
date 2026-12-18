# GC1 PASS_LINES (written BEFORE any new dev/test number; not changed after)

GC1 = "guess and check" on bm1 T1 (JS function -> Rust `solve`, graded by bm1's own grader: rustc + replay of the private rows).

## Arms (same checker budget K per item for b and c)
- a: current translator (lw1 lifter + lw1 typed printer), no search. Must reproduce bm1: dev 0.388, test 0.254.
- b: search, candidates in a FIXED order (default option first) and, separately, in a seeded RANDOM order. No learning.
- c: search, candidates ordered by a small LEARNED ranker trained only on TRAIN outcomes.
- The checker during search sees ONLY the prompt: rustc + the 3 prompt examples + rows the system makes itself by running the prompt's JS source on its own inputs. Never the private grader rows of dev/test.
- An answer is CLAIMED when it passed the checker. WRONG-CLAIMED = claimed but the bm1 grader gives 0. Counted and reported for every arm.

## Lines
L1 Arm a re-run gives the bm1 numbers (dev 19/49, test 29/114) within 1 item.
L2 TRANSLATOR (best of a/b, no learning) vs bm1 best on test: reported with n and SE; "better" only if gap > 2 SE (paired).
L3 The learned part earns its place only if c beats b (both the fixed and the random order) at the same K by more than 2 paired SE on TEST. Otherwise the report says plainly "the learned ranker did not earn its place".
L4 Wrong-claimed on test is reported per arm. Pass line: wrong-claimed <= 3% of test items for the chosen arm. Over that = FAIL of this line, said plainly.
L5 K, ranker settings, move set frozen on dev; test run once.
L6 5 right and 5 wrong test outputs are looked at by eye and written in REPORT before the numbers are trusted.
L7 Every number has n and a binomial SE; arm-vs-arm gaps use the paired SE of the per-item difference.
L8 Rules: no edit outside gc1/, CPU 2 threads, at most 2 processes, Idle priority, hard timeouts on every rustc and exe.

## Not claimed (stated now)
- Level TESTED only (replay), like bm1.
- The moves are hand-written alternatives (a translator's knowledge). Only the ORDER is learned in arm c. The search itself is not intelligence; the checker is exact only on the rows it sees.
