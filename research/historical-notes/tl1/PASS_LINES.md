# TL1 PASS_LINES (written BEFORE the final runs; never changed after)

Fixed setup
- Same net candidates for all methods: dx1/out/sketch_cands1000.jsonl (1000 proxy items, 60 net samples each, from f1/runs/big_kl1_aug.pt; the net is NOT re-run by TL1) and sketch_cands.jsonl (400 items). The 22 open (never solved) concepts: dx1/out/sketch_cands_open.jsonl.
- Baseline = dx1 sketch-and-fill (NC=60, pool size 6, budget 2500 ms), re-implemented inside tl1 with the SAME final check as the think loop (so the comparison is fair). The dx1 numbers (76.6% on 1000) are quoted only for reference.
- Think loop uses: same candidates, same pool, same time cap per item (2500 ms, pool built inside it).
- "Equal time": think loop mean ms per item <= 1.05 x baseline mean ms per item. If it is faster, the baseline is also run with a bigger budget and both are shown.
- Training data of the predictor: only dx1/data/train1500.jsonl programs (never the proxy items).
- Final check (both methods): a found program must fit ALL table rows, then pass fresh + aimed inputs vs the true program (2 seeds, 300+ inputs). If it fails, it is NOT accepted (search goes on). WRONG is counted by an independent stronger check (other seeds, 1000 inputs) on every accepted answer.
- Limits: 1-2 processes, Idle priority, 2 threads, free RAM > 4 GB (>5 GB asked by main session), no GPU, no money.

PASS (all must hold, else TL1 = FAIL; no rounding)
T1  1000 proxy items: think loop correct share >= baseline correct share + 3.0 points, at equal time (see above).
T2  Size buckets 2 and 3 (size >= 8): think loop gain over baseline >= 5.0 points on those items together (n about 500).
T3  WRONG = 0 for both methods on the independent check (every accepted answer).
T4  The 400-item set gives the same sign (think >= baseline) - the 1000 set contains it, so this is a consistency line, not new evidence.
Reported, not a pass line: the 22 never-solved concepts (solved count, both methods); how often the subgoal predictor is right (per blur level); where the loop re-plans; mg2's 35 real migration functions (only if they fit the old core language; otherwise stated as NOT measured and why).
A miss on T1, T2 or T3 is FAIL. Gains smaller than 2 standard errors (about 2.6 points at n=1000) are called "no gain", never "partly".
