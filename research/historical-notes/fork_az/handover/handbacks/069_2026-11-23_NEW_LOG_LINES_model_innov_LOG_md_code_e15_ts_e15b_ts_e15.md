time: 2026-11-23T23:58:19.612Z
source: agent-a8e045172380d4de7.jsonl
(helper output, saved verbatim; not owner text)

NEW LOG LINES (model/innov/LOG.md; code e15.ts, e15b.ts, e15c.ts, e16.ts, e17s.ts, e19.ts, summ15.ts; logs e15*_*.log). Child specs proposed WITHOUT the old program, toy programs (data1), judged on 300 fresh rows:
E15 | inverse rules + bank of all exprs <=4 nodes over inputs (peel list/rec/not/neg; add/sub/mul/cat/lcat/and/or with A from bank gives child table B; if with bank condition splits rows with don't-cares), 48 rows | train correct: size<=8 54/74, 9-15 13/68, 16-25 2/38 (depth 2); test 26-40: 0/131; ~35% of built answers WRONG on fresh rows (overfit).
E16 | oracle upper bound (static, 22k train + 653 test progs): even if an oracle picks the small child at each step, spine rule solves ~1% of 26-40. Gaps: cat/lcat with both kids big, map/fold/filter, if with big condition. With split + lambda rules the bound is 46% (bank 4) / 68% (bank 6), but needs depth 4+.
E15b | + cat/lcat constant split (k<=6, both kids solved), map lambda (body<=3 by enumerator on element rows), + counter-example loop (wrong fresh rows added, <=4 rounds): depth 2 train: <=8 81%, 9-15 46%, 16-25 11%, 0 wrong of 374; depth 3: 9-15 58%, 16-25 25% (2 wrong, size<=8).
E15c | depth 4 on TEST 26-40 (164 progs, ~10 s each): 40/164 = 24% built exactly, 0 wrong (depth 2: 1/131).
E15d | bank 5 depth 3: 10/82 vs bank 4 depth 4: 18/82. Depth beats bank width.
E17s | (idea 16) statement propagation (if branches inherit result statements; lcat kids inherit element statements): sound in all ~530 cases but prunes only 3-7% of candidates (24-49% only in rare cases). DROP as pruner.
E19 | why 124 of 164 fail: 40 (32%) no rule gap (search depth/time), 42 (34%) if with big condition, then lget 14, sat 11, floor 9, div/llen/slen 6.
E15e | "branches first" rule for big conditions: 15/82 vs 18/82 without. DROP.
Not done: idea 17 (learned child-table model) and 18 as separate runs: 18 (meet in the middle) is what E15/E15b are. Idea 17 left as the proposal "learned A-ranker": the search guide is what limits depth.

TOP 3
1. Counter-example loop makes proposals safe: wrong answers drop from ~35% of built to 0 (E15 vs E15b). Child tables guessed without the old program are only accepted when they survive fresh rows, so a bad proposal costs time, not correctness. Use in the full loop.
2. A no-oracle top-down proposer (bank of small tables + inverse per op + output split of cat/lcat + map lambda) rebuilds 81% of size<=8, 58% of 9-15, 25% of 16-25 and 24% of 26-40 toy programs exactly. Depth of inverse peeling matters more than bank width (E15c, E15d). Cost ~10 s per big program.
3. What blocks the rest: a third is search cost (needs a learned ranker of which small child to try), a third is "if with a big condition" (condition is not readable from output; extra rule did not help, E15e). Statements do not guess child tables (E17s, like E1/E13): use them to check, not to propose.
Caveat: toy generator (lcat-heavy, 30 of 40 built are lcat roots); results are on toy data1, not real code.
