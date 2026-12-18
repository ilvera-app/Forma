# RF1 PASS_LINES. Written BEFORE the final runs. Never changed after.

Setup (fixed): decoder nets trained from scratch on the same 40k items (f2 files with rows), same size (H512, 3 layers), same steps (6000, batch 96), same seed.
Control = no facts. Fact net = facts as extra input (train: true facts + checked facts mix, bits dropped at random).
Facts: 290 templates (rf1/facts.py). Check set = 20 of the 30 stored rows (visible rows inside it); the other 10 rows are FRESH rows used only to score.
"True fact" = holds on all 30 rows. Proposer = small net that sees only the visible rows (spec vector + which facts hold on them + which hold on the check rows).

P1 PROPOSER (held-out items, 1500 items never used for training): after proposing AND checking on the check rows,
   precision against the true facts (30 rows) >= 0.90, and recall of the true facts >= 0.60.
   Also reported (not a pass line): checker alone (no proposer), visible-rows-hold baseline.
   The proposer must beat the checker-alone precision, else it is reported as "no gain from the proposer".
P2 SAMPLING PROXY (1000 held items, 250 per size bucket, K 96, R 4, temp 1, same items and seeds for all nets):
   fact net with PROPOSED+CHECKED facts >= control + 3.0 points correct.
P3 LOOP, no pool, 12 layer projects (186 roots): fact right >= control right + 4, and WRONG = 0 for both.
P3b LOOP, bigger set long30: fact right >= control right + 3, and WRONG = 0 for both.
P4 NEVER-SOLVED: roots solved by the fact net that the control net does not solve (same loop, both sets): at least 3 more than the reverse (control only).
Any miss = FAIL for that line, written as FAIL. Nothing is rounded into a pass.
