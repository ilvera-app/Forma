# TR-C pass lines (written BEFORE any result; 2026-12-07)
Data: commits (no merges) in local repos (bd2 50, bd3 404; maybe a few clones) whose subject matches refactor|cleanup|clean up|simplif|perf|optimi|tidy|dedup|readab|speed up and NOT fix|bug|add|feat|support|revert|bump|release|docs|typo.
Pair = same named function before/after in one commit, text differs after removing comments/whitespace.
PRESERVING = both sides extracted by night4 closure.js, both load, both informative (>= 10 non-throwing calls, >= 3 distinct outputs), and identical hash on ALL calls of night4 doms (1,260) + pd doms2 (edge battery), plus idempotence column equal. Sandbox: node --permission, no write, no child process, empty env, network blocked.
D1 DATA: >= 300 preserving pairs from >= 50 repos.  (else FAIL, report the real count)
D2 PURITY: hand read of 30 random pairs in plain words: >= 24 (80%) are really "same job, human tidied it", not a bug fix / feature in disguise.
C  DOMINANCE (question c): "after is shorter" is called DOMINANT only if shorter(after) >= 65% of decisive pairs with repo-bootstrap 95% lower bound >= 55%. Otherwise: not dominant; list which other axes move with sign test (repo-bootstrap).
M  PREDICT (question d): features = exact differences (after minus before, antisymmetric, no intercept); logistic regression, leave-repo-group-out CV (5 folds by repo), random side order.
   M1: accuracy lower 95% bound (repo bootstrap) > 50%.
   M2: accuracy >= best single baseline ("shorter after" by tokens, also "fewer branches", "fewer steps") + 5 points.
   M3: shuffled-sign control (labels flipped at random) between 45% and 55%.
   All of M1,M2,M3 needed to say PASS. If "shorter" alone is within 5 points of the model, verdict: taste here = shorter (or whatever the best single axis is), no more.
Nothing is moved after seeing results.
