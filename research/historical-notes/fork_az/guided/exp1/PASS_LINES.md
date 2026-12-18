# EXP1 PASS LINES (written 2026-12-09 before any EXP1 number; known before: ZERO5 test baselines at 300k nodes: plain 73, HAND 91, HAND+mix 91, zero4 nets 95/95, ZERO5 round-12 nets (s0 90, s1 97); 0 of 8 hard tricks everywhere)
World: integer (U8/B4/T3 exhaustive, same ops). Test: ZERO5 test5.pkl (240 random expressions size 5..24). Equal NODE budget per task: BT = 300,000 for every arm (first pass + second stage together; a node = one op evaluation, python moves and table scans are counted too, scans of stored node tables count 1 per row).
Arms: NET (ZERO5 net alone), HANDMIX, PLAINEXP (plain first pass + experiments), COMB (net first pass + experiments, learned macros, pieces). Starting nets: ZERO5 round-12 nets seed 0 and 1.
Lines:
- E1 combined beats ZERO5 net alone: COMB >= NET + 15 of 240 for BOTH nets, paired bootstrap lower bound > 0.
- E2 hard tricks: >= 1 of the 8 (parity popc rev clp2 flp2 invgray absdu selnz) strict-solved by the wide judge (both shift rules, 16/32/64 random + 5 judges of pe where run) at <= 16M nodes by COMB. >= 3 of 8 is "strong". 0 is FAIL (no rounding).
- E3 landscape: on solved test tasks, median distinct verified programs per behaviour >= 5, 0 judge-bad. Training landscape up to 12 per behaviour.
- E4 cost: mean DAG ops of COMB solutions on tasks solved by both is lower than NET by >= 0.5 ops; gap to textbook on the named tricks that are solved is reported (textbook cost known).
- E5 self-training: COMB loop (retrain on landscape rows, 6 rounds, 2 seeds) held-out count at last round >= start + 15 in both seeds AND beats the same loop without experiments (single-solution rows, same node budget) by >= 10 in both seeds. Slopes + fits (linear / exponential / saturating, AICc) reported; "exponential" only if it wins AICc and >= 50% of bootstrap refits.
- E6 ablation: each move type removed (macros, pieces, mitm, residual, shannon, atoms, variant moves law/swap/resyn/forms/recomb): report change in solved count and cost; a move "matters" if removal drops >= 3 solved or raises mean cost >= 0.3 ops.
- E7 motif-family tricks (bit-trick-like families excluding the exact tricks): COMB solves >= 1.2 x NET (relative) on a 120-task motif test.
- E8 correctness: 0 judge-bad everywhere (scalar independent judge, full domain).
A line not met is FAIL. No rounding. Deviations are listed in REPORT.md.
