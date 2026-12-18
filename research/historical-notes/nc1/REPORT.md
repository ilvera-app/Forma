# NC1: execution-guided bottom builder + learned policy (2026-11-25)
(Written by a helper agent; saved by the main session; main session had counted out/a_*.jsonl and b_*.jsonl itself earlier.)
## Summary
1. Engine with value pools, merging, folds, exact checker, "unify" (execution-guided decision lists) + learned role policy.
2. Proxy 1000: 59.4% vs unguided 55.2% vs net 51.2%; but over-fits (table-only wrong) 2.2%.
3. Learned policy adds < 1 SE on top of unify; LEARNING CURVE FLAT (58.0 / 61.5 / 61.75; own traces 62.5): NO-GO for "keeps gaining with data".
4. Loop (12 layer projects, 220 roots): 212 vs 207/211, WRONG 0 (within noise).
5. Sketch-and-fill hybrid solves 309 of 400; NC1 adds only 9 more: the hybrid is the stronger core.
6. Not run: long sets, migration (no MG2 vocabulary).
Files: nc1/ (eng.ts, train_policy.py, runs/, out/, loopc/).
