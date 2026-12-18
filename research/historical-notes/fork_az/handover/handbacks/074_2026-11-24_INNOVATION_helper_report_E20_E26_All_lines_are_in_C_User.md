time: 2026-11-24T00:42:25.459Z
source: agent-aa52c2ad1c3d9c5d5.jsonl
(helper output, saved verbatim; not owner text)

INNOVATION helper report (E20-E26). All lines are in C:\Users\ilver\Desktop\AI\model\innov\LOG.md. Code: e20lib.ts, e20c.ts, e20t.py, e20s.ts, e20p.ts (profile), e21.py, e22.ts, e23.ts, e24.ts, e25.ts, e26.ts. Logs: e24_*.log, e26_d5_a.log, e26_d5_b.log.

NEW LOG LINES (short):
- E21 (C, zoom): editing one function opens 1.0% (long100) to 3.3% (long30) of concepts. Adding all transitive callers (worst case) gives 2.8% / 8-9%, p90 6% / 17%. So 91-97% of a repo stays blurry. Caveat: toy repos, no hub functions, about 3 concepts per function.
- E15e-union: "branches first" with the branch taken from the bank built 0 programs that plain search missed (base 18, with rule 15, union 18). DROP.
- E20 (B, learned ranker of the child to try): held-out AUC 0.987, but built 9/41 with it and 9/41 without, same time. DROP as placed. Profile of where new subproblems come from: if-condition loop 28% (95% on one prog), numeric add/sub/mul loop 44%, splits about 10%.
- E23: rank if-conditions by "share of rows in each group that one bank expression already matches". True cond is in the top 5% in 29% of cases (53% on small ifs). For if-subtrees over 12 nodes it is random (0.44). So no signal for big branches.
- E24 (A and B): gate the if loop with that score and try only the top K=15 conditions. 11/41 built vs 9/41, 0 wrong, 151 s vs 431 s (2.9x faster), nothing lost. K=8 gives the same 11. Depth 5 with K=15 gives 13/41.
- E22/E24b: branches first with Y solved recursively and the condition table solved as a NEW bool concept: 11/41, same extra programs as the gate. Combined with the gate: 12/41 in 156 s.
- E26: full run on the 164 test programs (26-40, no oracle, depth 5, bank 4, gate K=15, recursive branches, 15 s per round, 4 counter-example rounds): built 57/164 (35%), 55 correct, 2 WRONG on fresh rows. Baseline E15b depth 4: 40/164 (24%), 0 wrong, 1731 s. New run took 1332 s of CPU, so it is faster and +14 points correct (33.5%). The 2 wrong are built tables the 4-round counter-example loop did not fix. Raising the round limit should fix them (untested).
- E25 (D, laws): black-box homomorphism laws over list concatenation (map-like, fold-like) hold in only 1-4% of toy programs. DROP on toy data. Worth trying on the real 180 functions.

TOP 3:
1. E26/E24: a cheap condition gate (bitmask score of branch explainability, top 15) plus recursive branches plus depth 5. Big-program rebuild went from 24% to 33.5% correct, 23% less CPU. The gate alone is 3x faster. Needs a fix for the 2 wrong (more counter-example rounds) before it counts as "just correct".
2. E21: zoom is cheap on the toy repos. A one-function edit touches about 1-3% of concepts (worst case 3-9%), so most of the repo can stay blurry. Needs a check on real repos with hub functions.
3. E20/E23 together show the cost is in the if-condition loop, not in choosing the child. A learned ranker of children is useless at this point. If a learned model is used, it should rank conditions or row groupings. The big-condition blocker (branches over 12 nodes) is still not solved: the score is random there.

Not done: the learned (MLP) ranker for conditions, only the hand score. No other processes were touched. The 2-process limit was kept.
