# L3 PASS_LINES. Written BEFORE round 1 training. Never changed after.

Start: kl1_aug net (f1), no-pool 12-layer loop on the 186 held-out roots: 166 right, WRONG 0. Never-solved list N = the 20 held roots that are not right in that run (f1/loopc/out/loop_kl1_aug.jsonl).
Training uses TRAIN layer projects only (d2_train_*). Held-out projects and their programs are never used for training or for making tasks.

Measure per round (round 0 = start): the 186-root held-out no-pool loop (same stack as f1/loopc full.sh): right and WRONG; and how many of list N are right.

PASS:
L1  Round 3 (final net): right >= 172 of 186 AND WRONG = 0.
L2  Rise: right(round1) <= right(round2) <= right(round3), each WRONG = 0, and round 3 > 166 (no fall at any step: a round with fewer right than the one before is a miss).
L3  List N: >= 6 of the 20 never-solved roots right in the final net.
L4  Verify head: on held-out candidates (accepted vs rejected by the real checker), accuracy reported with a plain baseline; it is only used to rank samples, never to accept. Pass if its AUC >= 0.75 on held-out train-project candidates.
L5  Failure table: every failed train concept is classified; expressibility count reported.
A miss on L1 to L3 = FAIL for L3 as a whole. If rounds are cut for time, the report says so and counts missing rounds as FAIL. Never rounded.
