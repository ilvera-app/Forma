# EXP2 PASS LINES (written 2026-12-09 BEFORE any EXP2 number; nothing of EXP2 has been run yet)
Known before (EXP1, 240 held-out random expressions sizes 5..24, equal 300k nodes): NET s0/s1 90/97; EXP1 COMB 124/120; HAND+mix 91; 40 tricks at 1M: NET 26/24, COMB 31/30; 8 hard tricks: invgray (8-bit only), absdu in some runs; motif 120: NET 43/44, COMB 51/51; EXP1 loop flat.
Test = same files as EXP1 (test5.pkl 240, motif_test.pkl 120, 40-trick list, 8 hard tricks). World = integer U8/B4/T3. Equal TOTAL node accounting: a node = one op evaluation by the engine OR python exact evaluator; hashing a stored node = 1; one residual lookup = 1; one distance scan row = 1; building a closure / pair table entry = 1. (EXP1 arms keep the EXP1 accounting, which did NOT count distance scans: that favours EXP1 slightly. Said here once.)
Weights / sizes of the new moves are picked on a SEPARATE tuning set (120 new random expressions, other seed), never on the 240.
Arms (same 240 tasks, same budget): NET alone, EXP1 COMB (EXP1 code, unchanged), EXP2 deeper (E2D), EXP2 + distance bonus (E2D+DIST), HAND+mix + EXP2. Nets: ZERO5 round-12 s0 and s1.
Lines:
- X1 deeper MITM: E2D (or E2D+DIST, whichever is named in advance as the main arm = E2D+DIST if tuning says the bonus helps, else E2D) >= EXP1 COMB + 10 of 240 on BOTH nets, paired bootstrap 95% lower bound > 0 on both.
- X2 cost: mean (cost - best known cost on that task over all arms) on solved tasks: E2 main arm <= NET alone gap (EXP1 NET), on both nets, and E2 cost-aware beats E2 first-hit by >= 0.3 ops on shared tasks.
- X3 hard tricks: >= 3 of 8 solved STRICT (wide judge) and width-general (wide judge 16/32/64 AND fork_az/pe judge ok+gen) in at least 2 of 3 runs (runs: E2 net s0, E2 net s1, HAND+mix+E2), at <= 16M nodes. Fewer = FAIL.
- X4 40-trick list at 1M nodes: main arm >= EXP1 COMB on both nets (reported, not a gate); motif 120: main >= 1.2 x NET on both nets.
- X5 ablation: each addition removed (all-nodes left, unary closure, inverse not/neg, andn, pair table, distance order, first-pass bonus, cost-aware). A move "matters" if removal drops >= 3 solved. Reported, no gate.
- X6 loop v2 (>= 8 rounds, 2 seeds, ZPD sampler growth, goal-conditioned finishing rows from MITM compositions): E2-solver held-out count at round 8 >= round 0 + 15 in BOTH seeds, AND beats the control loop (ZERO5-style single-solution rows, net-alone self-play, same rounds, tested with the same E2 solver) by >= 10 at round 8 in both seeds. Linear / exponential / saturating fits with intervals reported; "exponential" only if it wins AICc and >= 50% of bootstrap refits.
- X7 memory: bytes per node measured (engine and MITM table), the node count that fits in the 2.5 GB wall reported; no gate.
- X8 correctness: 0 judge-bad everywhere (independent scalar judge on every solution).
A line not met is FAIL. No rounding. Deviations are listed in REPORT.md.
