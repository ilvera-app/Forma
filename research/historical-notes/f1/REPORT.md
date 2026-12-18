# F1: one model that does not forget (2026-11-25)
(Written by a helper agent; saved by the main session. Main session recounted: big_kl1_aug old loop 164/186 WRONG 0; real held exact-checked 75 = 51 non-constant + 24 constant.)

## Summary
1. PASS: ONE net (f1/runs/big_kl1_aug.pt, 4.8M weights, no mask, no routing): old loop 164/186, WRONG 0; real held 51 solved (W1: 30).
2. CAUSE of the "forgetting": NOT lost memory but an INPUT MISMATCH: the widened spec has an 84-feature block that is zero in old training data but non-zero on live old tasks; nets reacted to it. Zeroing it restored the old level.
3. FIX inside one net ("zaug"): during training paste random new-item feature blocks onto half of the old items; the net learns to ignore them for old tasks (0.7% probability on new tokens at old rows vs 20% before).
4. Best: bigger net (H768) trained from scratch with KL to the old net + zaug: proxy 0.6175 (old 0.6025), loop 164, real held 51.
5. Replay alone, EWC alone, KL alone did NOT fix it. Margin/separation loss: no gain; new and old output vectors were not close (cosine <= 0.2): the "answers too close" idea not supported here; the problem was the input shift.
6. Surprise predicts wrong guesses weakly (AUC 0.69); task size predicts better (0.82).
7. Limits: no hand check of the 51 yet; held tool version differs from W1's; attention / hierarchical variants not built.
Files: f1/ (PASS_LINES.md, lib/f1train.py, runs/, out/, loopc/).
