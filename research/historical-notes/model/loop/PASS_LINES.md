# M4 loop pass lines (written BEFORE the final runs; never changed)
Setup (frozen): head trained 6 epochs (picked on DEV = every 5th toy_train program, never on held-out), REAL=8 (try the realiser first when predicted size <= 8), FULLCAP 5.5, PROG 0.7, IFMAX 3, TOPK 5,
time cap 45 s per program for loop AND for the whole-wish baseline (same realiser, same counter-example loop). Settings were looked at on 12 held-out toy programs (sizes 12-40) in smoke runs, NOT on the big 40.
Sets: big 40 (data1 test sizes 26-40, same picking as tiny1/scale1); held-out toy programs of toy_heldout by size 3-11 / 12-25 / 26-40 (24 programs each, evenly spaced).
Numbers per set: built right / WRONG / can't, rounds, ms. "built" = final judge passed (2000 fresh + edge sets vs the hidden program).
Reference numbers (tiny1, other time budget): old whole-wish builder 9/40, oracle-cut ceiling 36/40.
L1  big 40: loop built >= 18 (2 x the old builder's 9).
L2  WRONG = 0 in every run of every set (loop, whole, random-head ablation).
L3  flatter curve: (loop built% on 26-40) / (loop built% on 3-11) is larger than the same ratio for the whole-wish baseline run here.
L4  big 40: loop built >= whole-wish baseline (this harness, same cap) + 4 programs.
L5  child-spec head: on held-out toy_heldout concepts, top-1 = the true cut (true op + true child tables) >= 50% and >= 8 x the random-proposal rate.
L6  ablation: loop with the trained head builds >= the loop with random proposal order, on big 40, by >= 3 programs.
Words: PASS only if met as written; otherwise FAIL. No "partly".
