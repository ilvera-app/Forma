# RC1 PASS_LINES (written BEFORE the final test runs; not changed after)

Task: bm1 T2 (examples -> program), test split (184 items, held out by source), grader = bm1/lib/g_t2.py (exact). Dev split (87) only for tuning.
Models (same data, same budget): RC = recursive core + checker feedback; RC-nofb = recursive, feedback zeroed; NR-small = one pass, same parameters;
NR-deep = one pass, 24 layers (same compute as RC, 12x the parameters). Solved = grader 1.0. Claim rule: first candidate that fits all SHOWN rows.

## Lines (all must be judged on test, n and binomial SE shown; a gap under 2 SE is "no difference")
P1  RC beats NR-small (equal parameters) by > 2 SE (paired) in solved rate, on all items or on >= 1 difficulty label (n >= 40).
P2  RC beats NR-deep (equal compute) by > 2 SE (paired) on all items or >= 1 difficulty label. (If it only beats NR-small: "wins at equal params, not at equal compute".)
P3  THINKING LONGER HELPS: the solved rate of RC at budget 5 steps is above its budget 1 step by > 2 SE (paired), and the curve does not fall.
    Control: NR variants get the same number of checked candidates (argmax + samples); the curve gain of RC must exceed the NR sampling gain.
P4  CHECKER FEEDBACK HELPS: RC beats RC-nofb at budget 5 by > 2 SE (paired).
P5  WRONG = 0: no claimed answer is graded wrong. Claim rule only uses the shown rows, so overfit claims (fit the 6 shown rows, fail hidden rows) are possible;
    any claimed-wrong > 0 is reported as a FAIL of P5, with the number. (No extra filter is added after seeing the result.)
P6  Beats the existing hybrid (dx1 sketch-and-fill 0.810, tl1 think loop 0.832 on test, recorded runs, they use exact search + Rust-free repair): informational only.
    These use a big exact search, so they are NOT an equal-compute baseline; RC is "pure net + 1 exact check per step".

## Not claimed (stated now)
- T3 (equivalence) is not run: the no-AI baseline "random testing" scores 1.0 on dev (bm1/out/baselines_t3.json), no room to measure a core.
- T1, T4, T5 not run (need other graders/Lean; out of the budget).
- One training seed per model unless stated. A difference smaller than 2 SE is "no difference".
