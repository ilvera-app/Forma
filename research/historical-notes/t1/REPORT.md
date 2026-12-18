# T1: night training by expert iteration on real data (2026-11-25 night)
(Written by a helper agent; saved by the main session.)

## Summary
1. NEGATIVE: every training-dependent pass line failed; 2 rounds of self-labelling on real code gave no gain.
2. THE CAP: only 1,048 of 10,326 real train concepts (10%) use types the model can express; 90% use any/maps/odd records/functions. Held-out: 78 of 888 expressible.
3. Round 1: 141 exact-checked programs; round 2: 144 (+4%).
4. Hand check of 50: only ~10 truly right (add, size, isEmpty, sum); many "exact-checked" are trivial fits (escapeHTML = identity because the aimed inputs never had special characters; isValidBIC = always false).
5. Training on ~180 pairs (2% of the mix) moved nothing: held loss 1.475 vs control 1.465; held real 11 of 78 for all nets; loop 131 vs control 126 (noise). WRONG 0 in all loop runs.
6. Verdict: the lever is WIDENING THE MODEL'S TYPE LANGUAGE (any/union, maps, records, runtime primitives as tokens) and STRONGER aimed inputs taken from the function's own literals/regex, not more labels.
Files: t1/ (PASS_LINES.md, PROGRESS.md, realise.py, pseudo.py, runs/, data/).
