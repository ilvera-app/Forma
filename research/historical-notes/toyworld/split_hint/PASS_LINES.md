# split_hint pass lines (written 2026-11-23 BEFORE the final run; hypotheses; NOT to be changed)

Setup: same programs as split2: (a) data1 held-out test (sizes 26-40), (b) core1's 180 hidden (seed 2). Same builder settings as split2 final_main
(KS=1,2,4,8, FACTORS=1.5,2.2,3.5,6, 20 s per round, 1500 checks, Q6 questions). H0 = no hints (split2 main, re-run here). H1 = root's direct children;
H2 = sub-expressions down to depth 2; H3 = all sub-expressions of size >= 3. Hints = value tables only (on the wish rows, grows with counter-examples), no position, no text.
"Structure copied" = the final program shares a subtree of size >= 5 with the old program (bound names normalised); compared as a rate of programs.

P1  Own-wish failures: 0 built programs that do not meet their own wish (all levels, both sets).
P2  WRONG-of-built: 0 on (a) at every level; at most 1.0% on (b) at every level.
P3  No placeholder / hint variable survives in any final program (0 leaks).
P4  H3, (a) sizes 26-40: built >= 50%.
P5  H1, (a) sizes 26-40: built >= 2x H0 (H0 is about 8.6%).
P6  Monotone use: (a) built(H3) >= built(H2) >= built(H1) >= built(H0) (a drop of at most 2 programs is still counted as flat).
P7  (b) 180 hidden: built at H3 >= built at H0 (no loss on small programs).
P8  Structure copied (subtree >= 5), rate over BUILT programs, (a) at H3: not more than 2x the H0 rate (if H0 has fewer than 5 built, the rate is reported with the counts and P8 is judged on the (b) set instead).
P9  Rows add up (built + can't = total; right + wrong = built); every can't has a visible reason.
P10 Wall time of all final runs under 50 minutes, at most 4 processes at a time.

Setup note (added before the final run, lines above unchanged): because of the 75-minute wall limit the data1 test set is the EVERY SECOND program of split2's 163 (82 programs, same order); the 180 hidden are all used.
