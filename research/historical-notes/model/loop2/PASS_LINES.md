# M4b loop2 pass lines (written BEFORE the final runs; never changed)
Setup: loop2 = M4 loop + (1) whole-realise-first for every concept (root: ROOTW ms, others: short enum try), (2) merged proposal kinds (bool and/or inverse, map lambda leaf, cat/lcat bank splits, constant cat/lcat splits), (3) ifbig = if with big condition (condition becomes a new bool concept, table = row labels).
Settings are tuned ONLY on dev programs (every 5th toy_train program, sets d3-11 / d12-25 / d26-40), never on big 40 or toy_heldout.
Final sets (same as M4): big 40 (data1 test sizes 26-40), toy_heldout buckets 3-11 / 12-25 / 26-40 (24 programs each, evenly spaced). Cap 45 s per program; big 40 also at 120 s.
Reference numbers = the M4 run (same sets, same seeds, same harness, saved in model/loop/out): M4 loop big40 12, 3-11 19, 12-25 8, 26-40 8; whole-wish baseline big40 9, 3-11 22, 12-25 10, 26-40 6.
Judge = same final judge (2000 fresh + edge sets vs hidden program).

L1  WRONG = 0 in every run of every set.
L2  big 40 at 45 s: loop2 built >= 18.
L3  NOT WORSE THAN THE WHOLE-WISH BASELINE ON ANY BUCKET (45 s): 3-11 >= 22, 12-25 >= 10, 26-40 >= 6, big 40 >= 9.
L4  NOT WORSE THAN M4 LOOP ON ANY SET (45 s): big 40 >= 12, 3-11 >= 19, 12-25 >= 8, 26-40 >= 8.
L5  big 40 at 120 s built >= big 40 at 45 s (the longer cap must not lose), and the number of timeouts that became builds is reported.
Words: PASS only if met as written; otherwise FAIL. No "partly". Also reported (no pass line): which proposal kinds (ifbig, map lambda, and/or) appear in built programs.
