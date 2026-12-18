# RS1: proven/checked restructuring with an e-graph (2026-11-25)
(Written by a helper agent; saved by the main session.)
## Summary
1. E-graph over LW1 terms (14 rules) + statement moves (early-return flatten, dead code, guards) + loop moves (to map/filter/fold when exactly equal) + module moves (inline, merge duplicates).
2. All 181 restructured and re-run vs node (500 inputs each): 0 wrong.
3. But the gain is small: nodes -2.7%; 85 functions smaller; loops turned into folds 0; mutable locals unchanged; duplicates merged 0 (real code rarely has those shapes / exactness blocks them).
4. Mostly style moves ("x===a||x===b" -> "[a,b].includes(x)", if/else-assign -> conditional).
5. Proofs via sx1: 1 proven, 1 bounded, 26 unknown, 57 not run.
6. "Clearer" = node count; no learned readability cost.
Files: rs1/ (ts/egraph.mjs, rules.mjs, stmts.mjs, loops.mjs, modpass.mjs, out/).
