time: 2026-12-09T12:07:19.952Z
source: agent-ac7f4235f962fc850.jsonl
(helper output, saved verbatim; not owner text)

EXP2 is done. The deeper-MITM pass line FAILS, the loop line FAILS, and the hard-trick line FAILS. Every judge check shows 0 bad. Full report: C:\Users\ilver\Desktop\AI\fork_az\guided\exp2\REPORT.md. Pass lines were written before any number: exp2\PASS_LINES.md. The MASTER.md milestone is appended. Nothing outside exp2 was changed.

**Setup**
- I copied the EXP1 code into exp2 and rebuilt the C engine as zc2.dll. The engine's own dedupe table now also stores each node's index and its Hamming distance to the target, so a MITM lookup is one C call with an exact row check.
- Equal accounting: every lookup, closure or pair entry, and Python evaluation counts as 1 node, with 300k total per task. Not charged: the engine's stored distance and the engine's own hashing, which EXP1 re-did. The EXP1 arm keeps its own accounting, which favours it slightly.
- Settings were tuned on a separate set of 117 new tasks. The chosen main arm: first pass gets 50% of the nodes, left nodes taken in order of distance to the target, distance bonus 0.2 in the first pass, cost-aware picking.
- The deeper moves were tried in tuning and gave 0 to +1, so they were left off the main arms.

**Controls (240 held-out tasks, 300k nodes)**
- NET alone: 90 and 97 solved on the two nets, same as EXP1.
- EXP1 COMB reproduced: 124 and 120.

**Arms (net 0 / net 1 solved)**

| arm | solved | difference vs EXP1 COMB (95% interval) |
|---|---|---|
| E2D (all nodes as left side, cost-aware) | 134 / 126 | +10 [2,18] / +6 [-2,14] |
| E2D + distance bonus (main arm, named in advance) | 134 / 129 | +10 [2,18] / +9 [-1,19] |
| E2D + deep moves (unary, shift closure, pair table) | 136 / 130 | +12 / +10 |
| HAND+mix + E2 (net 0 only) | 134 | +10 [1,19] |

- E2D adds +44 [32,57] and +29 [18,40] over NET alone.
- The deep-moves arm would pass numerically, but I chose it after seeing results, so it does not count.
- Ablation: a plain version with only xor/add/sub and nothing else solves 136 / 130, as many as anything. Removing any single addition changes the count by at most 3. The "deeper" moves add 0 to +4.
- The main gain over EXP1 comes from reusing the engine table and spending the rest of the budget on lookups, not from depth.

**Pass lines**

| line | result |
|---|---|
| X1: at least +10 over COMB on both nets, lower bound above 0 | FAIL (main arm net 1: +9 [-1,19]) |
| X2: cost gap to best known no worse than NET | FAIL (gap 1.56 / 0.99 for the main arm vs NET 1.11 / 0.30) |
| X2, cost-aware vs first-hit (needed 0.3 ops) | PASS: -0.63 and -0.68 ops on the same tasks |
| X3: at least 3 of 8 hard tricks strict and width-general in 2 of 3 runs | FAIL |
| X4: motif 1.2x NET on both nets | FAIL by a hair (main arm 1.28x / 1.18x; E2D alone 1.26x / 1.20x) |
| X6: loop v2 rises 15 and beats control by 10 | FAIL |
| X8: 0 bad | PASS |

- X2: HAND+mix+E2 gives the smallest programs (3.81 mean cost). The distance bonus makes programs bigger (about +0.6 ops).
- X3: at 16M nodes only absdu was found, by the net 0 run (strict and width-general on both judges, cost 13 vs textbook 5). The net 1 run and the HAND+mix+E2 run found none. A run with deep moves on found absdu again and nothing else. invgray was found by none of the runs. EXP1 found it via a residual stage I did not rebuild.
- X4: on the 40-trick list at 1M nodes, E2D finds 30 / 29 and NET finds 26 / 24. EXP1 COMB finds 31 / 30, so E2D is not above it. This was not a gate.

**Self-training loop v2** (8 rounds, 2 seeds, ZPD sampler, rows from MITM compositions plus 4 finishing rows per task, control = net-alone self-play with ZERO5-style rows)
- Held-out count with the E2 solver, round 0 to round 8:
  - Loop v2: seed 0 went 134 → 131, seed 1 went 126 → 131.
  - Control: seed 0 went 134 → 133, seed 1 went 126 → 132.
  - Round 8, v2 minus control: -2 [-11,8] and -1 [-10,8].
  - Round 8 minus round 0 for v2: -3 [-12,6] and +5 [-4,15].
- A linear fit wins the model comparison in all but one run, and the exponential fit wins in at most 5% of bootstrap refits. Slopes are about 0 per round.
- Self-play itself does get bigger with MITM: 25.9 and 25.2 of 48 solved, against 20.0 and 21.2 for the control. The held-out count does not move.
- The ZPD size sampler ran away to nominal size 30 in both modes.

**Memory**
- The engine uses about 380 bytes per node, so the 2.5 GB wall holds about 6.4M nodes.
- The MITM table adds about 3% on top. The node values (256 bytes each) are the limit.
- Storing hashes only and recomputing values would need an engine rewrite, which I did not do.

**Limits**
- The tuning set is small and the distance-bonus weight was picked inside noise.
- Deep moves were tested only at small sizes (pair table up to 100 nodes, unary-left up to 3000).
- The loops used 48 tasks at 600k nodes, one run per mode per seed.
- Hard tricks got one run per arm.
- A first version left 30% of the budget unused when deep moves were off. I fixed it, retuned (same pick) and reran the arms (same counts).
- Untested proposals: put EXP1's residual stage back on top of E2D for invgray, and hash-only storage to fit about double the nodes per GB.
