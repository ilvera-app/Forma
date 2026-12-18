# diffuse1 pass lines (written BEFORE the final runs; never changed afterwards)
Arms: TOP = scale1 top-first (split1 Gen.build, W2D3 model, MS=20000 per build call, BUDGET=1500 checks, k=1,2,4). DIFF = sketch + review rounds, same model, same MS and BUDGET per build call, same outer counter-example loop and same final judge.
Both arms run in the same session on the same PC. "built" = a program was returned and passed the outer loop; "right" = also passed the judge; WRONG = built but not right (counted exactly like scale1).
Big-40 = the fixed 40 programs of scale1 (data1 test, sizes 26-40), each arm run twice. Hidden-60 = core1 hidden, every 3rd (as scale1). Curve = fresh programs (seeds 31000+), buckets 3-11, 12-25, 41-60 fresh; 26-40 = the big-40.
Numbers below use the MEAN of the two runs where an arm has two runs.

D1  Big-40: DIFF built (mean of 2 runs) >= 2 x TOP built (mean of 2 runs), and DIFF has 0 WRONG in both runs.
D2  Hidden-60: DIFF built is not lower than TOP built by more than 3 points, and DIFF has at most 1 WRONG.
D3  Slope: least-squares slope of built% over the 4 buckets (index 0..3) is flatter (closer to 0) for DIFF than for TOP, by at least 25% relative.
D4  Not falling (the owner's goal): DIFF built% in bucket 26-40 is at least 60% of DIFF built% in bucket 3-11 (a real "does not fall" would be near 100%).
D5  WRONG over the whole curve (all DIFF runs, all buckets): at most 1 per 60 built programs, and never more than TOP's wrong rate by more than 1 program.
D6  Equal budget: DIFF mean ms per program on Big-40 is not more than 1.1 x TOP's. (If DIFF is faster that is fine.)
D7  A sketch really improves across rounds: in at least 5 of the 40 Big-40 programs (run 1), DIFF ends with fewer open holes than its first draft had AND at least one accepted fix changed a node at depth 0 or 1 (a "high" node). (Shows nothing is locked and that high fixes do something.)

Verdict rule (fixed now): "diffusion is better" only if D1, D2, D3, D5, D6 all pass. D4 passing means the owner's flat-curve goal was met. A failed line stays failed in the report.
