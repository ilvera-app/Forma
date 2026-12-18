# LP1: learned policy inside the AI loop (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. The AI now LEARNS which skill to apply per concept (tree-boosted Q(state, do vs skip) for 4 optional decisions: prove, translator form, translator replay, flag bug), from 10,883 logged rows incl. 7,506 exploration rows.
2. Held-out 6 libraries (never trained on): SAME quality as the hand rule (gate 29/29, typed 12/12, proven 4/4, bugs 4/4, refuted 1/1) at ONE THIRD of the compute (111 s vs 345 s).
3. What it learned: prove only short simple functions (skip long, loopy, string-heavy ones that time out); skip the translator replay when the typed form already replays clean; always flag suspected bugs.
4. Limits: quality equal, not better; small data; only 4 decisions learned; main step order still rule-based.
Files: lp1/ (mind.py, learn.py, train.py, evaluate.py, policy_model_frozen.json, logs/).
