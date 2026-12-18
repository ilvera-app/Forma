# split2 pass lines (written 2026-11-23 BEFORE the final run; NOT to be changed)

Final runs: (a) data1 held-out test programs (sizes 26-40): fixed subset = every ~4th program in file order test_0..test_15 (index floor(i * 653/163), 163 programs);
(b) core1's 180 hidden programs (seed 2). Questions: split2 uses Q6 (q1 edges + core1_fix2 Q5 edges in the pool, then Q4 questions at the built program's own
literals/flip points; skipped when a list has > 12 items or a text > 150 chars). split1 v1 is re-run in split2/results with its original Q3 questions on the same programs.
Head training: the heads were trained and looked at on a dev set (train_14, train_15) before these lines; the held-out test shards (test_0..15) were not used to choose anything.

S1  Own-wish failures: 0 built programs that do not meet their own wish (both sets).
S2  (b) 180 hidden: "can't" at most 14%.
S3  (b) 180 hidden: wrong-of-built at most 1.0%.
S4  (b) small programs (3-5): 0 wrong.
S5  (a) sizes 26-40: built at least 40%.
S6  (a) sizes 26-40: wrong-of-built at most 10%.
S7  Split2 built is at least as high as split1 v1 on BOTH sets (same programs).
S8  Held-out head accuracy (data1 test shards, true tables): IF head per-row >= 70%; CUT head per-row >= 75% (and the numbers are reported with the plain baseline).
S9  Every "can't" is visible and counted; rows add up (built + can't = total; right + wrong = built).
S10 Wall time of the final runs (all four jobs together) under 60 minutes, at most 5 processes at a time.
