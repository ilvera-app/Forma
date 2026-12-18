# split1 pass lines (written 2026-11-23 BEFORE the final run and before any generator result was seen; NOT to be changed)

Final runs: (a) data1 held-out test programs (sizes 26-40, subset if time is short, stated); (b) core1's 180 hidden programs (seed 2).
Wish for both = Q3-style question set on the old program (edge values + constants + checked pool, core1_fix/edges_q1.ts), then the learned splitter rebuilds.
Judge = core1_fix judge sets (2,000 fresh random + independent edge set) AND the built program re-run on its own wish with evaluators A and B.
Enumerator numbers for (b) are read from core1_fix/results/final2_*.jsonl (Q3 row), not re-run.

L1  Own-wish failures: 0 built programs that do not meet their own wish (both sets). Every split in a built program passed the kernel check.
L2  (b) 180 hidden: "can't" at most 14% (half of the enumerator's 28.3%).
L3  (b) 180 hidden: wrong-of-built at most 1.0% (same as Q3's 0.8%).
L4  (b) small programs (3-5): 0 wrong.
L5  (a) sizes 26-40: built at least 50%.
L6  (a) sizes 26-40: wrong-of-built at most 10% (informal guess, written before seeing anything).
L7  "Flat with size": (b) can't in the big bucket (9-12) at most 1.5 x the can't in the small bucket + 5 points.
L8  Model alone, held-out data1 test true-table wishes (non-leaf): top-4 idea contains a label idea for at least 90%; top-1 at least 60% (labels are ambiguous in about 17%).
L9  Every "can't" is visible (budget end or no legal move) and counted; rows add up (built + can't = total; right + wrong = built).
L10 Wall time of the final run under 90 minutes total, at most 6 processes.
