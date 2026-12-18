# R3: the thinker learns from REAL code (concept level) (2026-11-24 day)
(Written by a helper agent; saved by the main session. Results in model/r3/out/.)

## Summary
1. SHARPEN (show 1-2 statements of a real concept, predict the rest): F1 79.8 vs 63.4 best frequency baseline.
2. BIG CAVEAT: 245 of 364 real held-out concepts have an exact twin in train (locales, compat variants): F1 87.1 there; on the 90 truly NEW concepts F1 61.6 (non-trivial statements only 37.7).
3. Graph context helps a little on real code: +3.2 on concepts with a neighbour (random-edges control below no-edges).
4. USES (which repo functions a function calls, from statements/tables only, no names/code): FAIL: precision and recall ~27%; top-1 28% vs popularity 22%.
5. KIND (pure / state / callback / closure / shape): 96% (easy: types and table tags show it).
6. REJECTS (which input shapes fail): F1 78.4 vs 58.3.
7. TRANSFER: toy knowledge transfers weakly to real code (55.2 vs 51.7 baseline); toy adds nothing to real (80.2 vs 79.8). REAL DATA IS WHAT COUNTS.
8. Pass lines S1 S2 S3 U2 K1 K2 K3 T1 PASS; U1 T2 T3 T4 FAIL.
9. Limits: small MLP (not the graph transformer), statements tested not proven, same repos in train and held-out (no new-repo test), constants not predicted.

## Files (model/r3/)
PASS_LINES.md, r3lib.py, sharpen.py, run_sharpen_all.py, uses.py, kind.py, out/.
