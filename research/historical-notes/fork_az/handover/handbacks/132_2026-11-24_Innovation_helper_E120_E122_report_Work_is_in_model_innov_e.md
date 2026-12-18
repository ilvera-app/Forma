time: 2026-11-24T21:39:43.870Z
source: agent-a2cf3d6fb6f626db2.jsonl
(helper output, saved verbatim; not owner text)

Innovation helper E120-E122 report. Work is in model/innov/e120/ (copy of e117); G1/gpu not touched, one process at a time, WRONG 0 in every run.

NEW LOG LINES (also in model/innov/LOG.md):
- E122: rescue log over all 58 layer projects (default pool run). 1114 roots, built 887, right 866, WRONG 0. Log e120/out/cl122.jsonl holds 803 pool leaves, 1350 pool cuts with 1762 child pairs, and 629 decoder leaves. That gives 1828 distinct (table, expr) pairs, of which 1102 are usable without `call` and with at least 4 rows (E119 had 97). Cut ops: lcat 491, call 366, neg 64, sub 54, not 52, div 51, mul 49, `if` only 6. Counter script: e120/count_pairs.py. The log is ready for G1's distillation.
- E120: `call` tokens in the decoder. There are 32 slots (CALL0..31), one per nearby earlier project function. The callee is chosen by attention: (decoder hidden state @ Wq) dot (callee spec vector @ Wk), plus a slot bias. net_B stays frozen and only a small head is trained, so no replay is needed. Training data: 249k steps from 3600 train layer graphs with 20033 call nodes. Held-out teacher-forced check: call-node accuracy 32%, false-call rate 1.2%. I added a srv command `callees`, and dcheck now inlines calls. No-pool run on the 12 layer projects (186 roots): the baseline reproduces built 126 / right 122 (same as E118). With the call head it is built 129 / right 126, WRONG 0. 13 of the 168 accepted decoder leaves contain a call.
- E120b: same check on 15 other layer projects (STEP=4, 274 roots, no pool). Without the head: built 159 / right 156. With the head: built 166 / right 163, WRONG 0.
- E121: table-only `if` cut with no pool (IFCUT=1, `tryIfCut` in srv). It picks the split condition by how well each branch is explained by a constant or an input column. This score is hand-written, NOT a trained classifier. Direct test on 38 `if` roots from train graphs: a cut is made for 14 (37%). End to end it changes nothing (126 right, same as E120), because the loop's proposer proposes `if` almost never (tryIfCut was called 0 times; only 6 of 1350 pool cuts were `if`).

TOP 3:
1. E122: 1102 usable distillation pairs from 58 projects (11x E119). The roughly 40% of pair-uses that contain `call` are not usable until the vocabulary has `call`, which E120 now provides.
2. E120/E120b: call tokens are safe and help consistently (+4 and +7 right, WRONG 0). Gain is small because call cuts (366 of 1350 pool cuts) still need pool columns. Next step: call inside cut children, i.e. propose call cuts by inversion, or fine-tune with the 1102 pairs plus the call vocabulary on GPU.
3. E121 is negative end to end: `if` is not where the pool matters. The pool mainly cuts with lcat (36%) and call (27%).

Caveat: the call head was trained on the d2 train layer graphs. The 12-project and 15-project runs are held-out projects but share the generator, and the no-pool gap to the pool run (157) is still about 31 roots.
