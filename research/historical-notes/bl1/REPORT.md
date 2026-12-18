# BL1: learn bug location from 256 real bugs (bd2)
Saved by main from the helper's hand-back. PASS_LINES.md written before test numbers.
RESULT: FAIL. Test (3 repos, 34 cases): most-branches heuristic top-1 0.41; trained head on frozen Qwen vectors 0.10 (chance 0.11); shuffled 0.12.
Weak real signal: head beats shuffled on top-3 (+0.16 +-0.07) and on buggy-vs-fixed pairs (0.65 vs 0.49), but never beats the branch-count heuristic (pairs: 0.69).
Gc4 e2e (11 cases): A 0.60, C 0.36. e2e_lib (55): A 0.51, C 0.33.
Limits: 144 train cases, 21 repos; test mostly qs; 256-token cap; nested functions hurt.
Lesson: with ~150 bugs, frozen vectors + small head learn "big central function", which branch count does better. Needs far more bugs (bd3) or a different model.
