# RC1: TRM-style recursive core with checker feedback, bm1 T2 (2026-11-28)
311k-param recursive core (2-layer block reused, latent z + answer y, deep supervision, halt), checker verdict fed back each step. Equal-budget baselines (1,600 steps each).

| model | solved @4 (n=184) | claimed-but-wrong |
|---|---|---|
| RC recursive + feedback | 0.005 | 2 |
| RC no feedback | 0.005 | 3 |
| NR-small one pass | 0.005 | 4 |
| NR-deep 1.6M | 0.000 (0.011 @8) | 4 |

All pass lines FAIL. Models too weak to tell if recursion/feedback help (train fit ~10%, loss still falling). dx1/tl1 (exact search) 0.81-0.83 on same test.
Proposals (untested): subtree-level checker feedback, much longer training, tree decoding, agreement check before claiming.
