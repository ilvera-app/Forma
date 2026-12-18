# bigwish1: what blocks big programs (2026-11-23, CPU, model scale1 W2D3)
(Written by a helper agent; saved by the main session. Main session read every *.out summary line: all match the tables below.)

## Summary
1. Baseline reproduces scale1: big 40 built 7 and 6, 1 WRONG each (always the same control-char case); hidden 60: 46 and 46, 0 WRONG.
2. MORE TIME does NOT help: 100 s + 5x budget: 8 and 8 built. "Out of time" just becomes "no legal move" / "too deep".
3. FIRST MOVES are NOT the blocker: oracle true root idea 7; oracle at 2 levels 3; oracle true idea at EVERY node 3 (measurement only).
4. THE BLOCK: with the true idea forced everywhere, 31 of 40 die at "no legal move". The builder cannot MAKE the needed pieces: list literals, map/filter source lists, lcat cut, lget. Those come from a HAND-MADE bank of pieces of up to 3-4 nodes. Big programs need bigger pieces.
5. After one bad choice the depth-first search wanders (depth up to 21, 400-1300 checks) until time runs out.
6. Learned value score (wish-only): big 8 and 8, 0 WRONG; hidden 49 and 49. Inside noise on big. FAIL.
7. Bank match (a bank piece meeting the whole wish closes the branch): big 9 and 9; hidden 54 and 54 (90%, from 77%), 2.3x faster. Real gain on mid-size, not big.
8. Value + bank match: big 6, hidden 55, 0 WRONG.
9. Only 13 different big programs built across 13 runs: the same easy ones.
10. Pass lines: Q1 PASS, Q2 FAIL, Q3 FAIL, Q4 FAIL, Q5 PASS, Q6 PASS, Q8 FAIL on big.

## Big 40 (size 26-40)
| arm | built | WRONG | can't time/no move/deep/checks | mean ms |
|---|---|---|---|---|
| A0a baseline | 7 | 1 | 20/9/4/0 | 15,997 |
| A0b re-run | 6 | 1 | 22/8/4/0 | 17,009 |
| A1a 100 s 5x | 8 | 1 | 14/11/7/0 | 72,049 |
| A1b re-run | 8 | 1 | 16/10/6/0 | 116,468 |
| A2 oracle root | 7 | 1 | 17/11/3/1 | 13,237 |
| A2b oracle 2 levels | 3 | 0 | 11/20/3/0 | 9,072 |
| A2z oracle every node | 3 | 0 | 3/31/0/0 | 4,468 |
| A3a value | 8 | 0 | 11/4/0/17 | 13,124 |
| A3b re-run | 8 | 0 | 19/6/0/7 | 17,113 |
| A4 bankmatch | 9 | 1 | 19/8/4/0 | 16,059 |
| A4b re-run | 9 | 1 | 19/8/4/0 | 16,298 |
| A3+A4 | 6 | 0 | 24/4/1/5 | 16,895 |
Hidden 60: A0 46/46/46, A1b 47, A3 49/49, A4 54/54, A3+A4 55; 0 WRONG everywhere.
Failed nodes at oracle-every-node (events): list 61, map 51, lcat 43, lget 19, filter 11, mod/sindex/fold 20.

## Limits
40 programs (noise +-3). Value score: linear, 300 fresh train programs, val AUC 0.93. Oracle forces the idea only (pieces still from the bank), so oracle numbers are a lower bound.

## Files and re-run (toyworld/bigwish1/)
PASS_LINES.md, gen_v.ts, run_v.ts, enc.ts, model.ts, a0.sh, chain.sh, train_value.py, data/, summ.ts, results/. Flags: MS, BUDGET, ORACLE=1|2|99, VALUE=..., CACHE=1, BANKMATCH=1, NOHID=1, LOGV.
`sh a0.sh A0a 4`; `MS=100000 BUDGET=7500 sh a0.sh A1a 4`; `ORACLE=99 NOHID=1 sh a0.sh A2z 2`; `VALUE=data/value1.json CACHE=1 sh a0.sh A3a 3`; `BANKMATCH=1 sh a0.sh A4 3`.
