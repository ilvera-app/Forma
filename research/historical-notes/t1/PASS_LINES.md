# T1 PASS_LINES. Written BEFORE round-1 labelling and BEFORE any training. Never changed after.

Facts measured before writing (elig.py, no labelling yet): data_night has 10,326 real L0 train concepts, but only 1,048 are written in the types the net can speak (24 fixed types, <=6 inputs; the rest use `any`, maps, odd records). 863 of those 1,048 can be re-run on the real function (exact check). Held: 888 real L0 concepts, 78 expressible (62 re-runnable).
So the example line ">= 1,500 exact-checked pairs" is impossible (cap 863). My line is set below that cap.

Start net = gpu2/runs/long_m3_D3.pt (m3, H512 L3, 7500 steps, held loss 1.448). Realiser = net sampling (hard sweep K=300, 6 rounds, temps .8/1.2/1.6, counterexample rows) + affine leaf + edge split + up to 2 counterexample reruns (fresh rows from the REAL function). NO hand pool. Exact check = program equals the real function on 500 fresh aimed inputs (seeds 880011, 880012; seeds of the counterexample rows are different).

P1  round 1: >= 200 exact-checked real pairs that can be written as net tokens (usable for training).
P2  spot check 50 pairs read by hand (random): >= 45 are right for the concept (program does what the real function does).
P3  independent re-check of ALL exact-checked pairs with NEW seeds (990001..): 0 differ (any difference = FAIL).
P4  after training (m3, >= 10,000 steps, real2 + realcall + factory2 + pseudo-labels with blur views): G2 held loss < 1.438 (start 1.448; need >= 0.010 better).
P5  held repos: share of the 78 expressible held real concepts solved (table fit; exact when re-runnable) up by >= 5 points (>= 4 concepts) vs the start net, same realiser settings.
P6  no-pool loop, 12 layer projects (STEP=5, same harness as gpu2): right >= 136 of 186 (G2: 131, noise +-4), WRONG = 0 in EVERY run.
P7  round 2: exact-checked pairs with round-2 net >= round 1 + 10% (expert-iteration growth).
Anything below a line is reported as FAIL, not rounded.
