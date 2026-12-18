# PD near-twin critic (saved by main from the helper's hand-back, 2026-12-07)
Verdict: the tool works and the difference is exact and readable. The TASTE claim FAILS: difference-set signals do not beat "fix is longer" (~82%).
- P1 boolean exact world (331,590 functions, size<=10): 0 wrong in 2,000 pairs (independent 64-row recheck), words exist for 100% of 27,894 close pairs, hand check 20/20. PASS. No function of size<=8 has a cheaper function within 2 rows; at size 10, 10.4% do. Control 0-0.3%.
- P2 real text pool: edge battery splits only 22.7% of 'same output' pairs (control 0.8%) -> FAIL; hand check of splits 20/20 real special-case differences (4 not twins in job).
- Bug pairs: 145 usable pairs / 67 repos (needed 150) -> K1 FAIL. Best signal 56.5% vs 'longer' 80-82% -> J1-J3 FAIL. Fix label noisy (13 clear fixes, 4 unclear, 3 not a fix of 20).
- Use: plain-words 'differs exactly when ...' as an explainer and as the next question for the question-asker. Not a judge.
- Next: use the near-twin gap as a question (test vs t3's 2.6 questions on twin targets); bigger clean bug set (500+).
Files: fork_az/pd/ (bool_twin.py, mk_edge.py, run_pd.py, p3.py, hand2.txt, hand3.txt, bool_hand20.txt, results).
