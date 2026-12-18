# M15 PASS_LINES (LEARNED SUBGOALS: next-state head + loop templates). Written BEFORE the final runs. Never changed after.
Pilot (train graphs only, last 20% of graphs as dev, held-out files NOT touched): predicted states exact about 45% of fold items, learned head equal to "first accepted hypothesis" within 1 point. Lines below come from that.
Unit = a FOLD CONCEPT (a record rows: a rec accumulator counts as one item; it is exact only if ALL its fields are exact). Held-out = held-out graph files 0-4 (651 folds). Control = same run with the output column rotated by 7 rows (a wrong spec).

S1  Predicted-state exact (top-1 hypothesis that the checker keeps; states equal to the TRUE program's states on every row): >= 40% of held-out fold items.
S2  The learned head is not worse than "first accepted hypothesis" (exact count learned >= baseline).
S3  Control (wrong spec): the checker keeps a hypothesis for <= 5% of items.
S4  States kept by the checker but not equal to the true states ("consistent but wrong") <= 5% of kept items.
B1  Fold BODIES realised (held-out folds; source = true source column; body found by the small enumerator from the derived per-step rows, size <= 7, 600 ms; then the fold run on ALL rows equals the table): >= 30% of held-out fold items, with the control (wrong spec) <= 5%.
E1  Binder-blocked parents (E67/E70 list, fold children, source list taken from the generated POOL, source made its own item first, all-rows fold check): closes >= 5 of the fold children that the old direct fit left open (old: 2 of 16), control closes <= 1, none "overfit" (body also right on the true body's own table).
G1  Big 40, learned-only loop copy with the fold/filter/map templates ON: built right >= 12 of 40 (old learned-only: 10 of 40; same thinker server, same cap 45 s).
W   WRONG = 0 in every run (judge: 2000 fresh + edge sets against the hidden program).
Words: PASS only if met as written; otherwise FAIL. No "partly".
