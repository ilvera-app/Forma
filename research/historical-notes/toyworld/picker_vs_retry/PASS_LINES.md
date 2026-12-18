# Pass lines for picker_vs_retry (written BEFORE the final run; not to be changed after)

Question: is the LEARNED split picker needed, or does a cheap picker + run-and-retry do as well at the same check budget?
Data: splitter_v2/data_k2 (leaves-only library, 7 legal splits per wish), 1200 test wishes (10..15 parts), same exact check.
Check budget = leaf checks + split checks per wish (same counting as splitter_v2: the number reported as "checks").
Budgets: 10, 30, 100, 300, 1000. A wish is solved at budget B only if the program is found within B checks.

Pickers:
 P1  learned raw conv picker (splitter_v2 raw-A), k=1; if it ends in "can't" and budget is left, redo with k=2,3,... (checks add up).
 P1b same learned picker, but used as the ORDER of a depth-first search with backtracking (the fair twin of P2/P3).
 P2  random legal split order + execution feedback (depth-first with backtracking, depth limit 10) and P2id (same, iterative deepening).
 P3  non-learned score (children with the fewest distinct cared values first) + same feedback, DFS (P3) and iterative deepening (P3id).
 P4  learned picker, NO feedback, pure k=1 (never retries).
P2 and P3 count as their BEST variant (dfs or id) at each budget (this favours the cheap pickers).

HYPOTHESIS: "P1 solves at least 20 points more than P2 and P3 at budgets of 30 checks or less."
 H1: at budget 10: P1 - max(P2, P3) >= 20 points (all 1200 wishes pooled).
 H2: at budget 30: P1 - max(P2, P3) >= 20 points (pooled).
 Both must hold for the hypothesis to PASS. If P1 is not >= 20 points ahead, the learned picker is NOT shown to be needed at small budgets.
Other lines:
 W0. Wrong programs = 0 for every picker, checked with python ev AND both core.ts evaluators (behavior, behavior2). Any wrong = FAIL of everything.
 W1 (information only, no pass/fail): at budgets 300 and 1000 is P2/P3 within 5 points of P1? Reported either way.
 W2 (information only): P4 solve rate vs P1 at the same budgets.
