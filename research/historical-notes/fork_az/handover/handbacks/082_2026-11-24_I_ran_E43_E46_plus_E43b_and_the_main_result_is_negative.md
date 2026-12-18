time: 2026-11-24T03:56:41.827Z
source: agent-a887abf6238d03f15.jsonl
(helper output, saved verbatim; not owner text)

I ran E43-E46 (plus E43b), and the main result is negative. Statement filtering does not save checks on the real pool. All five have a line in `model/innov/LOG.md`. Scripts are in `model/innov/`: `e43.ts` and `e43prep.py`, `e44.ts`, `e45.py` and `e45b.py`, `e46.ts` and `e46_head.ts`. Result JSONs sit beside them. I did not stay for the full 2.5 hours: the experiments are done and the numbers are settled. I sent a short message to "main" after each experiment (E43/E44, E45/E46).

**New LOG lines (shortened):**
- **E43, statement cascade on the real pool (DROP for saving checks).**
  - I used 300 held-out items, with head proposals and the old bank merged per slot. Statements came from the parent-aware E39 model, with prior-only for contrast.
  - Walking the ranked pool costs 23,032 checks, and 248 of 300 items are found. The median is 3 checks.
  - The hard cascades cost more: 26.7k to 29.4k. Even oracle statements cost 23.5k.
  - A soft version (rank plus a penalty for violated statements) at best costs about 2% more than the baseline.
  - 61 heavy items hold 95% of all checks. In those, the true child is mostly not in the pool.
  - At stage 1, 34% to 49% of true children are lost at tau .5 and .3.
  - E38's 31% saving was measured against an unranked bank, and it disappears against the real ranked pool.
- **E43b, same test with a much bigger pool (DROP).** The pool was the top 500 head candidates and top 400 bank candidates, over 200 items. The result is the same: 31.8k checks for the baseline, hard cascades 34.7k to 44.2k, oracle 34.5k, best soft rerank 32.2k.
- **E44, relation statements (KEEP, weak).**
  - Relations are between children, result and inputs, such as last(A)<=first(B), len-sum, concat, disjoint and prefix. I mined exact rules from 5.6k train items and tested on 2.2k held-out items.
  - There are 42 prior rules and 55 parent-conditioned rules.
  - Precision goes 0.998 to 0.993. Recall goes 0.324 to 0.355 when a parent statement is added. For cross-child relations only, recall goes 0.310 to 0.327 and precision 1.00 to 0.988.
  - On the real pool (250 slots, siblings known), the rules pin a single survivor in 42% of slots, and oracle relations pin 50%.
  - That 42% is mostly the composition itself (concat, lensum and sum are implied by the op), so it is not a real gain. Recall of relation statements stays around one third.
- **E45, whole-graph zoom (NEGATIVE, plus an assumption-based estimate).**
  - I started blurry and realised a concept by looking up its exact statement set in 25 train shards, using 289 held-out graphs with 13.2k concepts. The root was correct in only 2 of 289 graphs, against 3 of 289 for refine-all. Zoom visited 24% of concepts against 31% for refine-all, but it makes no real difference to correctness. In 96 graphs (33%) the lookup was unique but wrong.
  - Statement sets are too weak to realise a concept by memory. A real realiser is needed.
  - The estimate from E45b uses measured one-step success by concept size: 0.93 at size 3, 0.75 at sizes 4 to 6, and 0.44 to 0.52 at size 7 or more. It shows a size cliff at 7 nodes, and that each cut loses 25% to 55%, so errors compound. It assumes a blurry concept can be realised for free, so it is not a test.
- **E46, inverse reasoning (DROP).**
  - I gave the generator an exact target column per slot, as inverse reasoning from siblings and the result would, and kept the 20 candidates closest to it at each size level. This is an oracle upper bound.
  - The true child is in the generated pool in 88.6% of slots without the target and 91.0% with it, over 120 items and 166 slots.
  - The 11% of misses are vocabulary or size limits, not pruning.
  - This also shows that most of E43's loss is ranking truncation. The child exists in the pool, but it is ranked below position 60.

**Top 3:**
1. **E43/E43b:** check-saving from statements is not available on the real pool. The learned ranking already finds a composing set in about 3 tries. The heavy cases are pool misses, which statements can't fix. The value of statements is explanation, rejection and proof, so the next gains are in the generator and ranker: fewer pool misses and better ranking of the true child, which is in the generated pool 89% of the time.
2. **E45/E46:** the one-step success cliff at about 7 nodes, and the finding that pool misses are mostly vocabulary or size, not pruning. Together they point at a richer child vocabulary and cuts that stay under 7 nodes. E45 also shows that statement lookup cannot be the realiser.
3. **E44:** relation statements give only about one third recall. Parent statements add 3 points, and the pinning gain is mostly the op's own composition. They are cheap and checkable as rules, but are not a route to the oracle.

**Caveats:**
- The statements were checked on the 40 table rows only, and the true child satisfies its own mined statements on those rows only 95.6% of the time.
- Pool membership in E43 uses column equality on the same 40 rows.
- E43 counts repeated combinations only once, and does not count the cost of testing statements. That cost was 102k to 374k statement tests, which would make the cascade look worse still.
