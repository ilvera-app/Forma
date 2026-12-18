time: 2026-11-24T05:53:37.007Z
source: agent-a9d63783325be0449.jsonl
(helper output, saved verbatim; not owner text)

Report: innovation loop E51-E60 (all in C:\Users\ilver\Desktop\AI\model\innov\, one line each appended to LOG.md; scripts e51..e60 .ts/.py, raw results *.jsonl). The loop ran about 2 hours. I only read model/data and thinker2. One head.ts copy (e57_head.ts) carries a per-type budget patch.

TOP 3
1. Generation is the lever, not ranking (E56, E59, E60). With the result-copy filter kept (no vacuous cuts), the shipped walk solves 140/200 held-out parents (70.0%) within 3000 checks. Three generator fixes lift that to 169/200 (84.5%): a larger budget only for the slot child types (E57), calls of the repo's own functions as columns (E58), and record constructors built from the known slot type (E60). Results are 149, 160 and 169 as each fix is stacked, and the full stack gains 31 parents and loses 2. No new training was used. In all 36 parents the walk failed on, a true child was missing from the candidate list. In none was it ranked too low. Total checks go from 47.7k to 63.2k, because the longer lists mean failing parents walk further.
2. The "36% of true children outside stage-1 top-300" from E47 is not a ranking cut (E51, E53b, E55). Pools are only about 150 candidates per slot, so K=300 never cuts anything. About 24% of slots have a true child whose column equals the parent's result. These are mostly lcat(X, []) wrappers and call wrappers, and the shipped list discards them on purpose. Allowing them raises solved parents from 140 to 164 of 200 and cuts checks by 64%, but it is vacuous. A control with only typed-EMPTY added (filter kept) stays at 140, so the whole gain is these pass-through cuts. In 48 of the 164 solutions the composing set contains such a child. They are most likely a random-program artifact and are not progress on real code.
3. E47's reranker barely helps in a real loop (E53). On 120 held-out items, solved within the budget is 93 for stage-1 order, 94 for the shipped reranker and 96 for E47. The +8.7 points of top-1 is only +2 solved items. The sibling feature costs about 645 partial 10-row evaluations per item, more than the roughly 3 checks per item it saves.

NEW LOG LINES (full text in LOG.md)
- E51: where pool recall is lost, held-out, 145 non-pass-through slots. True child in pool: P=40 80.7%, P=100 84.8%, P=250 88.3%, at 1.1 / 2.1 / 3.7 s per item. A uniformly bigger budget is not worth it.
- E51d: typed empty list for every list-typed slot. Pool recall +4 points, 0 extra solved items (E55 control).
- E52: 26% of parents (1697 of 6410) have a child above 6 nodes.
  - A deeper skeleton (open the big child, up to 5 kids) makes all children at most 6 nodes for 39% of them. The other 59% are blocked because a child is a binder (map/filter/fold/let). With lambda-body children, 76% would be possible.
  - On the same 80 big parents: original cut 31% composed, alt cut 44%, either 54%.
  - After E53b/E55 the alt cut rescued 0 extra, but the alt cut existed for only 9 of 36 big parents there.
- E52b: predicting "child above 6 nodes" from the behaviour table alone is useless (AUC 0.61). With the parent's code size it is 0.996.
- E53: real walk numbers as in top 3 above.
- E53b: unfiltered lists solve 94 -> 102 of 120 (shipped reranker), with the vacuous caveat above.
- E54: the concepts the generator cannot make are repo-level ones. Some child is a call in 17% of items, a record constructor in 7%, a binder in 10%. A call, a record, or a call parent appears in 36%.
- E55: pass-through finding as above.
- E56: failures analysis as above.
- E57: slot-type budget P=300 raises pool recall 78.1% -> 86.8% at 1.9x the time. Uniform P=250 gives about the same recall at 2.9x.
- E58: repo-function call columns raise pool recall 86.3% -> 90.8% and items with all children in pool from 85% to 90%.
- E59: integrated G1/G2 as above (140 / 149 / 160).
- E60: record constructors, 169/200.

CAVEATS
- "Solved" means a composing set exists on the 40 rows, not a proof, and not necessarily the true children.
- The sample is 200 parents from 4 held-out files.
- The call set is every lower-level function of the same repo. That is fair for real repos but untested on real code. The data are random programs.
- The untested idea for next (E54 note): treat pass-through and call wrappers as proven laws (lcat(x,[])=x, f(x)=x) used as rewrite moves, not as sampled cuts.
