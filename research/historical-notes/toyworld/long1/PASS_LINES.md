# long1 PASS LINES (written before the final runs; never changed)
Setup: repo of N core-set functions that call each other (N = 10, 30, 100, 300), rebuilt from behaviour, then an edit chain of >= 100 edits.
Judge (separate from the builder): fresh random inputs + 2 edge sets + type-order edge questions at the literals of reference and system code + equivalence prover where it applies.

L1. WRONG: 0 wrong functions after EVERY step (initial rebuild and each of >= 100 edits) for each N in 10, 30, 100, 300. (A function the system says "can't" is not wrong, but it is counted in L3/L4.)
L2. Full recheck: the whole repo (all N functions) is re-judged every step at N = 10 and 30, every 10 steps and at the end at N = 100 and 300. 0 wrong in every full recheck, and the cheap per-step check (only functions whose reference behaviour changed) never missed a wrong function that a full recheck found (0 disagreements).
L3. Built: at the initial rebuild >= 85% of functions are built at every N, and N=300 is within 5 points of N=10.
L4. Edits: >= 100 edits applied at every N; refused edits ("can't") <= 10% at every N. A refused edit leaves repo = reference (edit rolled back); never a silent wrong.
L5. Cost: mean per-step system cost (rebuild + validation + repairs, in ms CPU) at N=300 <= 2 x the same at N=10.
L6. Must-fail control: 5 subtle errors (wrong on < 2% of random inputs, but really wrong) planted at early steps: 5/5 caught by the per-step check at their own step (not later). Same planting with a weak check (random inputs only) is run to show what silent carrying looks like (reported, no pass line).
L7. All numbers come from scripts; every WRONG (if any) is shown with an example input/output.
