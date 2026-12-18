# MG2: loops, recursion, string building in the language (2026-11-25)
(Written by a helper agent; saved by the main session.)

## Summary
1. Language grown with exact JS meaning (165 unit cases vs node, 0 mismatches): folds over chars/ranges, early exit (some/every/find), Number()/String(), Map/Set, bounded recursion.
2. ONE net (warm from F1, vocabulary 524 -> 713, F1 anti-forgetting recipe): old loop 166/186, WRONG 0.
3. Synthetic NEW loop programs: 45 of 117 solved (38.5%), every family at least 1.
4. REAL libraries: 6 of 35 rebuilt (MG1: 4; line 10: FAIL); NONE of the real loops/recursion rebuilt; 0 of 5 in 3 extra libraries.
5. Object-field check now refutes the earlier fake fit (stringify) and accepts the right program.
6. Rust printing of loops written but untested; no Rust claim.
7. Verdict: the net learned loops on synthetic programs but did NOT transfer to real library loops (Levenshtein double loop, parsers, deep compare): real loops are far bigger than the synthetic ones. Supports the new core (execution-guided building for larger pieces).
Files: mg2/ (PASS_LINES.md, lib/, ts/m2srv.ts, runs/mg2_net.pt, out/table_mg2.json).
