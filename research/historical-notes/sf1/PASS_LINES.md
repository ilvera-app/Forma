# SF1 PASS_LINES. Written BEFORE the runs. Never changed after.

Question: does SKETCH-AND-FILL (net writes whole programs, exact bottom-up search repairs one subtree) inside the full project loop beat the r10 BASELINE?
Baseline = r10/loopc arm "base" (best learned-only loop: f1 net + e155 pieces XDL, XBAN, ALPHAPOOL, hard sweep, CEXROUND 2). Its numbers are the r10 files out/lay_base, l30_base, l100_base (same code, seeds, projects).
SF1 arm = the same loop + one new sweep (after the net sweep, before the hard sweep) on every concept still open: net samples, then fill. Every accepted fill is a normal leaf; it goes through the loop's OWN check (4000 random + edge + aimed + literal/mutation inputs) and the counterexample rounds (CEXROUND 2 + XBAN) like every other leaf.
Same subsets as r10: layer every-2nd (29 projects, 562 roots; baseline 519), long30 (14 projects, 420 roots; baseline 385), long100 s211+s414 (2 projects, 200 roots; baseline 192).
NOISE = 3 roots (r10 measured: two runs of the same arm differ by about 3 on the layer subset).

PASS (all needed):
 P1  layer: SF1 right > 519 + 6 (= 2 x noise), i.e. at least 526 of 562.
 P2  WRONG = 0 in every SF1 run on every set (wrong = the loop claims ok and the hidden judge says it differs).
 P3  long30 right >= 385 and long100 right >= 192 (no loss), and at least one of them above baseline by > 4 roots.
 P4  EQUAL TIME: SF1 wall time per set is reported next to baseline wall time. If SF1 needs more than 1.15 x baseline wall time on layer, a CONTROL arm (the baseline with more net samples, hard-sweep HR and HK raised until its wall time on layer is at least that of SF1) is run on layer, and SF1 must beat the control by > 6 roots. If the control cannot be run in the time, the result is called "NOT equal-time shown" and is not a pass.
Verdict "sketch-and-fill is in the loop (pass)": P1+P2+P3+P4. If P2 fails: fail, whatever else. If P1 fails: "not shown". Failure is reported as failure, never rounded into a pass.
Also reported (no pass line): the concepts that were never solved by the baseline and are solved by SF1, in plain words; time per set; how often the fill came from a loop-body hole or two holes.
Limits: 2 processes, OMP 2 threads, Idle priority, CPU < 85%, free RAM > 4 GB, no GPU/money.
