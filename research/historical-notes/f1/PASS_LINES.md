# F1 PASS_LINES. Written BEFORE the final runs. Never changed after.

Goal: ONE network (one set of weights, W2 vocabulary 524 tokens, no routing, no second model) that keeps the old skill AND has the new skill.

Reference numbers (measured before):
- Old skill: old net (long_m3_D3, old vocabulary) no-pool 12-layer loop 166 of 186, WRONG 0. W1 net 148, W1a 150, A1 (replay x3) 130 of first 10 layers vs old 145.
- New skill: W1 real held (w1b net, realise1): 30 solved of 517 expressible (exact-checked, non-constant).
- Cheap proxy (sampling loop on 400 old held items, K 96, R 4, old-token mask): old net 0.6025, A1 0.49.

Rules for the methods:
- Same widened vocabulary (W2, 524 tokens), same net size (H 512, 3 layers) except method (e); same training steps (6000, batch 96) for a, b, c, d; same data (old D3 pools + new syn1/syn_all2/syn_w2a, last 600 of each new source held out).
- Screening by the proxy (sampling loop on 400 old held items) + old-token teacher-forced loss on heldval + new-held teacher-forced loss. The full 12-layer loop and the real held run only for the best 1-2 nets.

PASS (final, for the best net; ONE net must pass BOTH):
F1  OLD LOOP: no-pool 12 layers, same script as W1/W2 (loop/full.sh, DECNET = the net, W2 vocab, old-token mask): right >= 163 of 186 AND WRONG = 0.
F2  NEW SKILL: real held (w2 realise2.py, 517 expressible, RK 300, RHR 6, same counting as W1: status exact-checked, non-constant): solved >= 30 (the W1 number).
F3  Both from the SAME weights file.
Proxy gate (only to choose which nets get the expensive runs, not a pass): proxy correct >= 0.57 (old 0.6025).
A miss on F1 or F2 is FAIL for F1 as a whole. Never rounded. If no net passes, the report says FAIL and gives the best numbers.
