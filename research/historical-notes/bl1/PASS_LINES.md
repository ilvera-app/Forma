# BL1 pass lines (written before any test number)

Data (frozen): bd2 clean bugs, built by build.py -> out/cases.json, out/pairs.json, out/data_list.txt.
Split by repo: md5(repo) % 10 -> 0-7 train, 8 dev, 9 test. The 20 gc4 e2e libraries are never in train/dev
(bd2 bugs from them form a separate extra set "e2e_lib"). Extra held-out: gc4 e2e real bugs (one case per file).
Each function text: first 256 Qwen tokens only. Pair texts > 900 chars: both versions cut at the same place,
~200 chars before the first difference.

Task L (location): rank all functions of the buggy (parent) changed file(s); hit if a fix-changed function is top-1 / top-3.
Ties broken at random (expected value over tie order).
Task P (pair): given buggy and fixed version of one changed function, pick the buggy one (chance 0.5).

Arms: A heuristics (longest, most branches; one variant + direction chosen on dev);
B frozen Qwen surprise (mean log-p, min log-p, worst-10% log-p; one variant + direction chosen on dev);
C logistic / tiny MLP on block-8 mean vectors (trained on train, settings chosen on dev);
C-shuf = C with shuffled labels (mean of 20 seeds); D = C + B features.
The best learned arm (C or D) is chosen on dev.

PASS (task L) only if, on test top-1:
  1. best learned arm - max(A, B) > 2 paired SE (max(A,B) = the better of the dev-chosen A and B on test), AND
  2. best learned arm - C-shuf > 2 paired SE.
Paired SE = sd of per-case difference / sqrt(n cases).
Same rule reported for task P (accuracy) and for the gc4 e2e set, as extra lines.
Anything else = FAIL, said plainly.
