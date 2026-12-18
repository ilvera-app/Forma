# core1_fix2 pass lines (written BEFORE any result; not to be changed)

Runs: `CAP=400000 SMAX=8 sh run.sh <tag> 60 <seed> 12` for seeds 2 and 3 (dev/look runs allowed), and fresh seed 4 ONLY in the final run.
Judge: core1_fix random 2,000 + edge set, PLUS judge3 (judge3.ts, new code: exhaustive small strings over a tiny alphabet with control chars, number grid with doubles near integers/halves).
"Wrong" = built but differs on any of the three sets.

1. Counts add up (built = right + wrong; + can't = 180); 0 built programs fail their own answers.
2. Q6 wrong-of-built = 0 on seed 2, seed 3 and seed 4 (all sizes).
3. Q6 "can't" is not worse than Q3 "can't" (same seed) by more than 1 point.
4. Q6 breaks no program that Q3 built right (0 broke).
5. Q6 questions per program stay under 10,000 on average.
6. Every remaining wrong case (any variant Q4/Q5/Q6 and Q3 under judge3) is listed with first differing input and looked at.
7. Total wall time of the three final runs under 40 minutes (12 processes).
