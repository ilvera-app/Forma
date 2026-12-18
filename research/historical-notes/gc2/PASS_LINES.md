# GC2 PASS LINES (written BEFORE any dev/test number; not changed after)

Task: guess-and-check on bm1 T3 (same or not + counterexample) and T4 (find the bug input).
Loop: PROPOSE inputs -> CHECK by running in node (hard timeout 200 ms per function call) -> claim
"same" / "no bug" only when the whole budget found nothing. Budget = number of node calls per item
(one call = one input run on both sides). Budgets 50 / 200 / 1000. Official scores = bm1 `grade.py --grade`.

Arms
- a  random inputs (bm1 baseline generator). No learning.
- b  hand heuristic: random + values taken from the code text (number literals, +-1, minus, 0, empty,
     -0, NaN, Infinity, domain edges; string literals for T4). No learning.  = TRANSLATOR-style score.
- c  learned proposer, trained on bm1 TRAIN only, reads the code (token features), mixed 50/50 with b. = WITH-AI score.
- T4 extra (labelled PROPOSAL, decided before numbers): during search only the shown function + doc +
  examples are used. Because a bug input can only be checked against the intent, T4 also gets a
  "twin" check: small edits of the SHOWN code (the inverse of common slips: operator swaps, +-1 on
  numbers, swapped ?: branches, method swaps) that still give all 3 example outputs. Input search looks
  for inputs where shown and twin differ. Arm b-twin (no learning) says "bug" if any twin differs;
  arm c-twin uses a learned choice (frozen Qwen2.5-Coder-0.5B log-likelihood of twin vs shown, threshold
  fit on TRAIN) to rank twins and decide. The private original is never run during search.

Lines
L1 Arm a at budget 200 reproduces bm1's random-testing number on T3 test (0.922) within 2 SE. 
L2 MAIN: c beats b by more than 2 paired SE on TEST at the same budget (checked at 50, 200, 1000,
   T3 and T4 separately). If not, it is written "c did not beat b" plainly.
L3 Budget: report score vs budget for every arm. "c saves calls" only if c at a smaller budget reaches
   b's score at a larger budget (within 1 SE) on test.
L4 Wrong-claimed (said "same" / "no bug" but grader disagrees; and said "different"/"bug" but graded 0)
   is counted and reported for every arm. A "different" claim in T3 always carries a checked counterexample,
   so wrong "different" claims must be 0; any non-zero = a checker bug, reported.
L5 Settings (generator mix, threshold) chosen on dev only; test run once with frozen settings.
L6 Look at 5 right and 5 wrong cases (by eye) before trusting any number; listed in REPORT.
L7 Every number with n and binomial SE; gaps under 2 SE = "no difference".
L8 Rules: OMP_NUM_THREADS=2, Idle priority, at most 2 processes, no GPU, no network, no edit outside gc2/.

Not claimed (stated now)
- T3 "same" claims are only TESTED (no difference found in the budget); bm1 labels are proven by z3 / exhaustive.
- T4 "bug" from the twin check is a GUESS about intent (the twin may be the wrong one); only the grader knows.
