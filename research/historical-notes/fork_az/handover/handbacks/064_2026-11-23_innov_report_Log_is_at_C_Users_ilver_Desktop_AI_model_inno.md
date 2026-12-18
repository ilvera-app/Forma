time: 2026-11-23T21:59:09.683Z
source: agent-a0be4991b10a822a4.jsonl
(helper output, saved verbatim; not owner text)

innov report. Log is at C:\Users\ilver\Desktop\AI\model\innov\LOG.md (E1, E1b, E2, E3, E4, E5, E6, E7, E8). Code is in the same folder: ev.py, e1.py, e1b.py, e2.py, e3.py, e4.py, e5.py, e6.py, e7.py, e8.py. I ran for about 1 h, not the full 2.5 h. A speed-up from parallel rounds is not shown, because on random toy data they are only equal to sequential (E4). The real concept graphs in model/spec/out are still small (long30 is 6 train and 2 heldout graphs).

All numbers come from toy random trees or from the small spec/out graphs, so check examples before trusting them.

Results:
- **E1 (statements vs size):** about 1.7 statements are enough to kill 71-77% of single-edit mutants, and that count stays flat from 4 to 40 nodes. Statements alone do not pin a function (28-58% of mutants survive); the rest needs table cases.
- **E1b (hard mutants):** for rare-branch mutants (differ on 4% of inputs or fewer), statements kill only 42-55%. Random table cases needed to kill 90% jump to a median of 24-214.
- **E8 (aimed table cases):** choosing table cases where nudging an input flips a comparison or if cuts the cases needed. Median for size 6-15 goes from 121 to 17, and for size 16-40 from 85 to 11. For size 41+ it barely helps (183 to 145). The mean is noisy.
- **E2 (cut by meaning):** cutting only at ite/cmp/not gives uneven pieces (max 20-27 nodes, against 12 for size-balanced cuts), so it needs a size cap too. It only wins on fewer inputs per piece. Dropped as stated.
- **E3 (denoising objectives):** a mix of scatter-drop, subtree-drop and blur matches every specialist within 1 point. Single-type training transfers badly (blur-trained gets 0.325 on subtree-drop, against 0.45 for the mix). Accuracy plateaus around 46% because the toy tokens are random, so this toy cannot rank harder objectives.
- **E4 (parallel vs sequential):** one parallel round gives 0.158 exact trees, against 0.165 for 100 sequential steps. The masked nodes are independent in this toy, so it must be re-tested on real graphs.
- **E5 (shared sub-concepts):** in 3000 synthetic programs, 69% share a repeated sub-tree. The 180 real functions are too tiny (about 4 nodes, mostly a-b) to say anything.
- **E6 (spec picks the op):** on the real graphs, the statement text predicts the realising op for non-call concepts at 71% (majority baseline 10%). It never finds "call a known function" (recall 0).
- **E7 (spec copied up):** 47-58% of parent statements are copied from a child, mostly "never fails". The rest are result-shape facts that follow from the op.

Top 3 ideas for the builders:
1. **The checker should choose the table cases.** Aim them at branch boundaries instead of random points (E8, E1b). Statements alone do not pin a function, so every concept needs statements plus a small, well-chosen table.
2. **Split the thinker into two heads.** REALISE (spec to op) works from the statement text, 71% on non-call concepts. "Call a known concept" needs a separate REUSE head that matches a spec to a library concept (E6).
3. **Train denoising on a mix:** random statement or node drop, whole-subtree drop (the real "cut" task), and blur. The mix is free and robust (E3). Decode all concepts of a level in one parallel round. It lost nothing on the toy (E4), but verify on the real spec/thinker data. Also cut by meaning plus a size cap, not by meaning alone (E2).
