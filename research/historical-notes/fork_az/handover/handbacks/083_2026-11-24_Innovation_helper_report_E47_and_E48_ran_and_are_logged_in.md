time: 2026-11-24T04:38:02.853Z
source: agent-a8a2283a39e12af2d.jsonl
(helper output, saved verbatim; not owner text)

Innovation helper report. E47 and E48 ran and are logged in C:\Users\ilver\Desktop\AI\model\innov\LOG.md. E49 was not run and E50 was not attempted. I stopped before the full 2.5 h loop because the first E47 dump had a key bug (I used ser() instead of colKeyOf(), so the true child was never found) and the rerun used up the time. No processes of mine are left running.

**E47 (RANKING), positive**
- What I built: a learned reranker that scores each candidate together with its siblings' candidates. The main new feature is a soft compose check. It puts the candidate in its slot, lets the siblings take their top-6 candidates, and measures how many of 10 rows the parent's skeleton gets right. It also uses the relation to the top sibling.
- Training and test data: 900 train items (shards 42-47) and 420 held-out items, 610 slots. In 64.1% of these slots the true child is inside the stage-1 top-300 list at all, which caps every number below.

| Ranker (610 held-out slots) | Top-1 | Top-3 | Top-10 |
|---|---|---|---|
| Shipped rr_final | 36.7% | 52.3% | 58.2% |
| Same old features, retrained | 36.2% | 50.8% | 58.4% |
| New sibling-aware | 45.4% | 61.6% | 63.8% |

- Median rank of the true child is 0 for every row.
- Item level (all children of an item ranked in the top k): shipped 23% / 39% / 40% at top-1 / top-5 / top-10, new 37% / 47% / 48%.
- Caveats:
  - The soft compose feature is a partial check, so some of the gain is checking moved into the feature.
  - I did not measure the real number of checks until a composing set is found.
  - Only 900 train items were used.
  - 36% of true children are outside the stage-1 top-300 even though the generated pool holds them (E46: 88.6%). Stage-1 recall is now a bigger loss than ranking.
- Files: e47.ts (dump), e47final.ts (train and eval), weights in e47e/wf_new.json.

**E48 (VOCABULARY), negative**
- What I added to the pool: lambda bodies and library concepts.
  - Lambda bodies are map/filter/sum/max/min/prod/count/any/all over list sources, with bodies enumerated on the flattened elements (size ≤3). That adds about 1300 columns per item.
  - The 48 library concepts are applied to pool columns, adding about 1000 columns per item.
- Result on 100 held-out items (137 slots): true child in pool 89.8% → 92.0% with both (+2.2 points). The pool grows from about 1770 to about 4000 columns.
- 25 slots (18%) are lambda children. The base pool already covers 20 of them (80%), because on the 40 table rows they equal a simpler column. Both extensions together get 22.
- The 10% of misses are not missing token kinds. They are mostly children bigger than 6 nodes, which matches the E45b cliff.
- Files: e48.ts, e48_result.json.

**E49 (keep cuts small), not run**
- The generator never builds children above 6 nodes, so a "child under 7 nodes" filter does nothing on generated children.
- The real question is choosing a cut whose children are smaller. That needs alternative cuts as data, and the items don't have them.

**Top 3**
1. E47: ranking with sibling candidates gives +8.7 points top-1 and +5.6 top-10 over the shipped reranker, and +8 points at item level. The next step is to measure real check counts and to raise stage-1 recall past the top-300 cut.
2. E48: do not add lambda or library tokens to the generator. The gain is +2.2 points for a pool more than twice as large.
3. The remaining misses are size and recall, not ranking or vocabulary. The next model-track work should target recall (the 36% outside the top-300) and the size cliff (cuts with smaller children).

Not done: no E49 test and no new wild idea (E50).
