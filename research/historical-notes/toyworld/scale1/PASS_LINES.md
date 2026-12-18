# scale1 pass lines (written BEFORE the final runs; hypotheses; not changed afterwards)
Setup: models W1 (H=80, about 70k params), W2 (H=192, 274k = split1), W3 (H=400, about 1M). Data D1 = 50k samples (random part of data1 train), D2 = all 202k data1-train samples,
D3 = D2 + about 500k+ new samples (new seeds, sizes 3-40, verified). Same EPOCHS for every run (equal steps per example). Held-out = data1 test (16 shards, sizes 26-40 programs), never trained on.
Node size classes (by size of the node): small 2-5, mid 6-12, big 13+. A = true tables, B = derived child wishes.

P1  W2: big-node top-1 on A rises at least 5 points from D1 to D3.
P2  W2: big-node top-1 on B (derived child wishes) rises at least 5 points from D1 to D3.
P3  W2: overall top-1 (A and B) rises with data in order D1 < D2 < D3 (each step at least +0.5 points).
P4  At D2: W3 beats W1 on big-node top-1 (A and B averaged) by at least 3 points, and W3 beats W2 by at least 1 point.
P5  Size head: W2 mean node-count error on big nodes (A) falls at least 10% (relative) from D1 to D3.
P6  Still rising at the largest point: W2 big-node top-1 (A+B averaged) gains at least 2 points from D2 to D3 (D3 is about 3.5x D2).
P7  End to end on the fixed 40 big programs (26-40): the best model builds at least 4 programs (10 points) more than the W2xD2 model.
P8  End to end: on the 40 big programs no model has more than 1 WRONG (built but different from the hidden program).
P9  End to end on the 60 core1 hidden programs: the best model built is at least 78% (split1 v1 was 80.6-81.1%) with at most 1 WRONG.
P10 Money line (the decision rule, fixed now): "a bigger GPU run is clearly worth it" only if P1, P2, P4, P6 and P7 all pass. If P1 and P6 pass but P7 fails: "skill rises on the parts, but not yet on whole programs".
