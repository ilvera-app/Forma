# T5 PASS LINES (written BEFORE any result). A miss is a FAIL. No rounding.
World: exact boolean world of fork_az/work (6 vars, ops and/or/xor/not, leaves x0..x5,0,1, size = node count). Engine = COPY of boolenum.c (fork_az/work untouched).
REAL DATA: night2/a/fp.jsonl functions that take a number. I re-run them (sandbox: node --permission, no write/child/net, cleared env) on x = 0..63.
Each function gives 6-variable boolean tables: x is the 6 input bits. (a) if output is true/false: 1 table. (b) if every output is an integer 0..63: 6 tables (output bit 0..5). Else dropped. Constants and tables equal to x_i or not x_i are dropped. Same table from many functions is counted ONCE.
Call this set REAL.

## TEST A: "ask the best question" (intent = a set of functions, sharpened by questions) + how predictable is the intent
S = all functions of min size <= 10 (331,590 words, from the engine).
A0 early kill: REAL contains >= 100 distinct tables that lie in S with min size >= 3. Else test A = FAIL (too little real data).
Game: target t in S. Rows are revealed one at a time (a row = one of the 64 inputs, its output). Consistent set = words of S that agree on all rows shown. Steps = rows shown until consistent set has exactly 1 word.
Policies: RANDOM (random row order, mean of 20 seeds per target), SPLIT (greedy: row whose count of ones in the consistent set is closest to half), and CONTROL SORTED (rows 0,1,2,... in order).
A1 SPLIT mean steps <= 0.70 x RANDOM mean steps on REAL targets. (Control: same on size-matched random targets of S. If control does not show the same, it is a bug and the test is void.)
A2 SPLIT identifies EVERY real target in <= 24 steps (log2 |S| = 18.3).
A3 (predictability): after 8 random rows, the SHORTEST consistent word (ties: counted as hit only if the shortest is unique and equals t) equals t. Report hit rate for REAL and for size-matched random S targets (same size histogram, 20 draws). PASS if REAL hit rate >= control + 10 points. This says real intent is "more predictable" than a random function of the same length. If REAL <= control, say so: intents are not more predictable.
All three needed for a PASS of test A. Report each separately.

## TEST B: taste = library learned by compression from what survives, no labels
B0 early kill: REAL has >= 300 distinct tables (any size, incl. not in S). Else FAIL.
Split: REAL tables split by package (hash of package name, even/odd) into TRAIN and TEST. A table that occurs in both is removed from TEST (no leak).
Solve = target table found with program size <= 9, where library words count as leaves of size 1 (and x0..x5,0,1 leaves, library fixed at L = 12 words). Budget 9 fixed now.
Learned library (from TRAIN only, no TEST): round 1: take the shortest programs of the TRAIN tables solved without library; count every sub-term word of size >= 3; choose 12 by saving (occurrences x (size-1)) greedy; round 2: re-solve TRAIN with round-1 library words (first 6), recount, choose final 12. RANDOM library: 12 random sub-term words of size>=3 from the same TRAIN programs (50 draws). RANDOM-S library: 12 random words of S of size 3..6 (50 draws).
Also swap TRAIN and TEST (2 folds). Count TEST tables solved.
B1 learned solves more TEST tables than NONE (no library) in both folds.
B2 learned solves >= 15% MORE (relative) than the mean of RANDOM and RANDOM-S, and its count is above the 95th percentile of those draws, in both folds. (if the cap of the engine is hit, the run is void)
B3 report net cost too: total size of TEST solved programs + the 12 library definitions (size of each), vs NONE on the same tables. Report only.
