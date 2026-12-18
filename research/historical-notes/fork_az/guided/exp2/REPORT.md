# EXP2 REPORT (2026-12-09). Deeper meet-in-the-middle (MITM). Short, plain words.
Pass lines were written first: PASS_LINES.md. Numbers: analyze2.out, progress_arms2.md, progress_ablate2.md, progress_tricks2.md, tr_*.out, t40_2.out, motif2.out, analyze_loop2.out, memtest.out.

## One line
Deeper MITM is only a little better than EXP1 and the pass line FAILS. Main arm (E2D+DIST, named before) is +10 [2,18] and +9 [-1,19] of 240 over EXP1 COMB (line: +10 on both, bound above 0). The "deeper" parts (two levels, unary closure, pair table) add 0 to +4. A plain one-level version with all nodes as left side is as good. Hard tricks: 1 of 8 (absdu), line was 3. Self-training loop v2 is flat, same as the control.

## What was built (fork_az/guided/exp2/; nothing else touched)
- Engine copy zc2.c: the engine's own dedupe table now also stores the node index, and each node's Hamming distance to the target. A lookup of a residual row is one C call with exact row compare on hit (so the MITM table costs no extra hashing, no sort; 8 byte hash + 4 byte index per slot).
- e2.py: left side = ALL stored nodes (in distance order or stored order), forms xor / add / sub both ways / or / and / mask-select (and with neg(0/1 node) or 0/M node), right side lookup also through not and neg inverses (so andn, orn, xnor come out), optional: shift closure on a pool, unary f(a) on the left, pair table t = a op (b op c). Cost-aware: after the first hit keep scanning 20k more lookups, take the cheapest DAG. First pass = net/hand engine for 50% of nodes.
- Accounting: every residual lookup, closure/pair entry, python exact evaluation = 1 node, total budget 300k equal for all arms. NOT charged: the per-node Hamming distance the engine stores (inside its own per-node work) and the engine's own hashing (already paid as evals). EXP1 arm uses the EXP1 code unchanged, which re-hashed all nodes and did not count distance scans.
- Picked on a separate tuning set (117 new tasks, tune.pkl, both nets): f1=0.5, left order by distance, first-pass bonus 0.2 (+3, inside noise). Deeper moves tried in tuning: unary-left 100/500/2000: +1, shift pool: 0 to -2, pair table 30/60/100: 0. They were left OFF in the main arms. A first version left 30% of the budget unused when deep moves were off; fixed, retuned (same pick), arms rerun (same counts).

## Controls first (240 held-out, 300k nodes, 0 judge-bad everywhere)
NET alone 90 / 97 (same as EXP1). EXP1 COMB reproduced 124 / 120.
## Arms (net s0 / net s1)
| arm | solved | mean cost | vs EXP1 COMB (paired 95%) |
|---|---|---|---|
| NET | 90 / 97 | 4.06 / 3.70 | -34 / -23 |
| EXP1 COMB | 124 / 120 | 5.58 / 5.31 | 0 |
| E2D (first-hit off, cost-aware on) | 134 / 126 | 4.94 / 4.48 | +10 [2,18] / +6 [-2,14] |
| E2D first-hit | 134 / 126 | 5.57 / 5.16 | same |
| E2D + distance bonus (MAIN, named) | 134 / 129 | 5.51 / 5.43 | +10 [2,18] / +9 [-1,19] |
| E2D + deep moves (not tuned in) | 136 / 130 | 4.93 / 4.48 | +12 [4,20] / +10 [2,18] |
| HAND+mix + E2 (s0 only) | 134 | 3.81 | +10 [1,19] |
Over NET: E2D +44 [32,57] / +29 [18,40].
## Lines
- X1 deeper MITM >= COMB+10 both nets, bound > 0: FAIL (main arm s1: +9 [-1,19]). The unnamed deep arm would pass numerically (+12/+10); it was picked after seeing results, so it does not count.
- X2 cost: FAIL for the main arm. Gap to best known (all arms): main 1.56 / 0.99, E2D 1.12 / 0.36, NET 1.11 / 0.30, EXP1 COMB 1.94 / 1.38. Cost-aware vs first-hit on the same solved tasks: -0.63 / -0.68 ops (that part PASS: line 0.3). HAND+mix+E2 gives the smallest programs (3.81, gap 0.22). The distance bonus makes programs bigger (+0.6). EXP1's finding (bigger programs) is fixed by cost-aware, not by the bonus.
- X3 hard tricks (16M nodes, 2 GB node cap; judges: wide 16/32/64 + pe 5 widths both shift rules): FAIL. E2 net s0: absdu (strict, width-general, both judges, cost 13 vs textbook 5). E2 net s1: 0. HAND+E2: 0. A deep-moves run (s0): absdu again, nothing else. invgray not found at all (EXP1 found it 3 times via the residual stage that EXP2 dropped). parity popc rev clp2 flp2 selnz: 0.
- X4 40 tricks at 1M: NET 26/24, EXP1 COMB 31/30, E2D 30/29, E2D+DIST 28/29 (not above EXP1; not a gate). Motif 120: NET 43/44; E2D+DIST 55/52 = 1.28x / 1.18x (line 1.2 on both: FAIL by a hair on s1); E2D 54/53 = 1.26x / 1.20x; EXP1 51/51.
- X5 ablation (main arm 134/129): remove not/neg inverse 135/127; remove mask 135/128; left order by stored order 134/129; cap at 20000 left nodes 134/129 (the budget never gets past that many); remove first-pass bonus 134/126; remove cost-aware: same count, cost +0.6; ONLY xor/add/sub, nothing else: 136/130. Nothing "matters" by the -3 rule except the bonus on s1 (-3). The simplest one-level version is as good as everything.
- X6 loop v2 (8 rounds, 2 seeds, ZPD sizes, solutions from the E2 solver, rows from MITM compositions plus 4 finishing rows per task): FAIL. E2 count by round, v2 s0: 134 134 133 137 138 133 139 133 131; s1: 126 133 133 133 132 130 133 130 131. Control (net alone, ZERO5 rows, same sampler) s0: 134 138 132 138 135 132 132 133 133; s1: 126 125 126 130 137 131 130 134 132. Round 8 v2 minus control: -2 [-11,8] and -1 [-10,8]. Round 8 minus round 0: -3 [-12,6] and +5 [-4,15] (line +15). Linear wins AICc in all but one run (v21 saturating); slopes per round -0.1 [-0.8,0.5], +0.1 [-0.4,0.6] (control: -0.4, +1.0 [0.3,1.7]); exponential never wins more than 5% of refits. Net alone: v2 s0 90 -> 100 (+10 [1,19] over its start, +7 [-2,16] over control), s1 97 -> 92: noise. Self-play is bigger with MITM (25.9 / 25.2 of 48 solved vs 20.0 / 21.2; mean cost 4.4 / 4.6 vs 3.8 / 4.0) but the held-out count does not move. The ZPD sampler ran away to nominal size 30 by round 4-8 (k=12, clip), so many tasks were too big; same in control.
- X7 memory: engine about 380 bytes per node (P=256; measured by process growth: 384, 379, 419 at 0.2M, 0.9M, 1.06M nodes). The MITM table adds no extra bytes beyond the 4-byte index per hash slot (about 3%). 2.5 GB holds about 6.4M nodes. A 64-bit-hash-only side table would be 12 bytes per node, but the node values themselves (256 bytes) are what limits; storing only hashes and recomputing values would need an engine rewrite (not done). Lookup speed: 100k rows in 0.02 s.
- X8 correctness: 0 judge-bad in every arm, ablation, loop, trick, 40-list, motif.

## Plain reading
1. The gain over EXP1 (+10 / +6..9) comes from cheaper bookkeeping (engine table reused, no re-hash) and spending the whole rest of the budget on lookups, not from depth. Two-level moves (pair table, unary side, shift closure) found 2-6 more tasks at most.
2. Failures stay failures: more lookups on near-miss nodes do not find a residual piece, so the pieces are simply not in the first-pass table. The bound is what the first pass stores.
3. Programs: cost-aware picking halves the extra size of MITM programs; HAND guide gives the cheapest ones.
4. Self-training: still flat. Finishing rows and bigger self-play do not raise the held-out count.
## Limits
Tuning set small (117); one engine seed; weight 0.2 for the bonus picked inside noise; deep moves tested at small sizes (pair table m<=100, unary-left <=3000); loops 48 tasks x 600k, 8 rounds, one run per mode per seed; hard tricks one run per arm; invgray was found by EXP1 through a residual stage that was not rebuilt here (not combined). Proposal untested: put EXP1's residual stage back on top of E2D for invgray; store hashes only to double nodes per GB.
