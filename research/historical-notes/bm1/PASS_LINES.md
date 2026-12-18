# BM1 PASS_LINES (written BEFORE the items and the baseline numbers; not changed after)

BM1 is a MEASURING STICK, not a model. It passes when the stick is sound, not when some model scores high.

## Lines
L1 Every family has 200-500 items in total, split by SOURCE into train / dev / test. No source (repo / Mathlib module / generator family) is in two splits. A script checks it (`python grade.py --check`).
L2 Every family has an EXACT grader that needs no human and no model: T1 rustc + replay vs recorded real JS rows; T2 run the answer program on held rows + fresh inputs; T3 label proven by z3 or by exhaustive check, answer graded by label and by running the counterexample; T4 run the answer input against the intent fact; T5 Lean accepts.
L3 CONTROLS: for every family `python grade.py --controls` shows
   - positive controls (a known-right answer) that grade 1.0, on at least 20 items per family (T5: at least 10),
   - negative controls (wrong answers: empty, wrong type, a near-miss, a copied example) that grade 0.0, on the same items.
   Any control graded wrongly = the family FAILS this line, and is reported as failed.
L4 TRIVIAL BASELINES (length / type / name / majority / constant answers) score near chance on TEST. "Near chance" = within 2 standard errors of the chance level for balanced yes/no families (T3, T4 verdict); for open families (T1, T2, T5) the trivial baseline must score under 5%. A family that fails this is reported as shortcut-prone with the number, not hidden.
L5 Every item has a difficulty label (easy / medium / hard) from a stated rule, and the report shows the baseline score per label.
L6 BASELINES.md has: the trivial heuristic, our current best system per family WHERE IT CAN RUN ON THE ITEMS (a system that cannot run is written "not run: reason", never a number), and an oracle upper bound where one exists (labelled as oracle, not a model).
L7 Every number comes with n and a binomial standard error. A gap smaller than 2 standard errors is called "no difference".
L8 Examples are looked at by eye before any number is trusted (2 per family are printed in REPORT).
L9 No edit outside `bm1/`. CPU: 2 threads, at most 2 processes, Idle priority, hard timeouts on every exe.

## Not claimed (stated now)
- T1 gives level TESTED only (replay on recorded rows). A formal proof exists only for the 181 lifted functions of pv3; these items are outside them. No PROVEN claim for T1.
- T1 grades the rows where the real JS returned a value. Rows where JS threw are not graded (the Rust side has no agreed way to say "threw" yet).
- T3 labels: "same" = proven by z3 (integers / bool expressions) or equal by an exhaustive check of a stated finite domain (then it is BOUNDED, labelled so). "different" = a real counterexample run on both programs.
- T5 closing patterns are fixed and listed; a lemma that closes the goal only by other means is graded as a miss.
