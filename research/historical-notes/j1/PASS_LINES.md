# J1 pass lines (written 2026-12-05 ~22:25, before any test-set model number)
Seen before writing: static reachability counts only (how many fixes the edit space can express). No model, no judge result on a test bug by any arm.
Design is a PROPOSAL (not the owner's confirmed design): discrete codes = tree-edit templates mined from real git history of non-test repos;
blurry rounds = where in the tree, which code; sharp rounds = fill the holes, then re-rank the exact edit.

Split: by repo, sha1(repo) mod 10 in {8,9} = test. Never trained on. Duplicated test edits removed from history.
Test set: all clean test bugs whose environment builds, tests pass at fix and fail at parent under the sandbox. Unreachable ones stay in the set.
Score: bug is FIXED@N if one of the arm's top-N candidates passes the judge (first pass counts) AND a hand look says it is a real fix
(same behaviour intent as the real fix). Test-pass-but-not-real counts as failure and is reported separately.
N = 30 judge runs per bug (if time forces a smaller N, it is the same for every arm and stated).
Arms: R0 = no practice (supervised only). R1..Rk = after k practice rounds on train repos with the judge. SHUF = same pipeline, labels and
judge outcomes shuffled. HAND = fixed heuristic (executed code, words from the new test, how common the edit is); no learning.
Error bars: bootstrap over test repos (95%), paired differences between arms. Secondary (no judge): rank of the exact real fix, several seeds.

PASS lines (all on hand-checked FIXED@N):
 L1 learns at all:      best practice round > SHUF, paired 95% interval above 0.
 L2 practice helps:     last round > R0, paired 95% interval above 0.
 L3 keeps improving:    fixed count does not fall from any round to the next, and last > R1.
 L4 beats hand rule:    best practice round > HAND, paired 95% interval above 0.
 Anything else = FAIL for that line. A tie or a gain inside the error bar is a FAIL.
Kill signal: reachable upper bound so low (under 10 test bugs) that L1-L4 cannot be separated -> report at once.
