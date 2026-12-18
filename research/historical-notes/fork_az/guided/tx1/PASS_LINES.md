# TX1 pass lines (written BEFORE any result; not moved)
Data: 2 node miners, TypeScript parser only (no code from repos is run), git read-only. Window: last 1200 non-merge commits per repo. Horizon H = 365 days.
Labels per function VERSION (a body that lasts until the next change): fix365 = next change within 365 d is a fix commit (message regex or verified bug commit of bd2/bd3); rewrite365 = next change within 365 d is a refactor commit (regex or tr/c verified pair); survive365 = no change for 365 d. Versions alive at the first commit of the window are dropped. Versions with fewer than 365 d of follow-up are dropped. Moves/renames are followed. Deleted-within-H and mass-commit (>25 code files) endings are dropped.
Leakage: exact cross-repo duplicate bodies (token-normalised hash) are removed from train AND test. Splits are by repo (5-fold, grouped).
Stratified AUC = mean of AUC inside bins of (repo-size-decile x age bucket x log-size decile); a model must beat the baselines in THAT.

T1 (survival model predicts fix365, repo-held-out): pooled AUC >= 0.60 AND stratified-by-size/age AUC >= 0.55 AND repo-bootstrap lower bound > 0.50 AND beats best baseline (size, complexity, churn so far, authors, age, all baselines together as logistic) by >= 0.02 AUC.
T2 same for rewrite365 (by refactor commits).
C1 shuffled-label control (labels shuffled inside repo): AUC in [0.47, 0.53]. Else the model is not trusted.
C2 size-matched control: the AUC with score residualised on log-size and age (rank within size decile) must stay >= 0.55.
X1 transfer (score trained ONLY on survive365 labels): after side of 454 refactor pairs scores higher: >= 60%, repo-bootstrap lower bound >= 52%, and >= 'shorter' baseline + 5.
X2 transfer: fix side of the 145 bug pairs (eval half 60) scores higher than the buggy side: >= 60%, lower >= 52%.
X3 transfer: owner-style rulings x3 (127 decisive): >= 65% and above 'shorter' + 5 (weak proxy, my rulings).
"One taste" claim only if X1 AND X2 pass. Any miss is reported as FAIL, no rounding.
Hand check: 30 examples in plain words + top features.
