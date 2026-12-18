# selfplay1 pass lines (written BEFORE the final bench runs; never changed)
Setup: base = W2D3 picker. Round r picker = base fine-tuned (same recipe) on [self records of pools 1..r] mixed with old data. Control = same recipe on the generator's true-tree records of the SAME solved programs (same count of programs, same inputs). Final benches at NORMAL budget (MS 20000, BUDGET 1500), shared bench (40 per bucket), base measured in the same run.
P1  Pool solve rate (long budget) rises: round-2 picker solves at least 3 points more of pool 2 than base solves of pool 1 (pools differ, same sizes: noise about +-3).  [info]
P2  0 WRONG in every bench run of every picker.
P3  Final bench 26-40 (40 programs): round-2 self picker builds >= 1.5 x base built (and at least +3 programs).
P4  Final bench 26-40: round-2 self picker builds at least 3 programs more than the control picker.
P5  Final bench 41-60: round-2 self picker builds no fewer than base.
P6  Final bench 3-11 and 12-25: round-2 self picker builds no fewer than base minus 2 per bucket (no loss on easy ones).
Verdict rule: "own solutions help" only if P2, P3, P4 pass. If P3 passes but P4 fails: "more data helps, own solutions not shown better". Otherwise fail. Quick runs (10 per bucket) are signal only, not pass/fail.
