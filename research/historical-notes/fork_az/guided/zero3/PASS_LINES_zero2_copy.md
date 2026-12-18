# ZERO2 PASS LINES (written 2026-12-08 BEFORE any guided-search number; only the plain-enumeration eval counts of the boolean ladder were known)
Question: does a LEARNED search guide, retrained on the search's own verified solutions (expert iteration), compound in a CLOSED exact world, at EQUAL node budget?
Node = one candidate evaluation (one op applied to stored values), counted the same for every arm. Dedupe by behaviour in every arm.

## Worlds
- W1: boolean, 6 variables, 64-bit truth table, leaves x0..x5, F, T, ops not/and/or/xor (same as fork_az/work/boolenum.c). Judge = exact equality of the 64-bit table + independent python re-evaluation of the printed program.
  Held-out set = 60 functions per true minimum size (from the exhaustive ladder, sizes 5..12) = 480 tasks, fixed seed, never used for training. Easy = sizes 5-8. HARD = sizes 9-12 (240 tasks).
  Fixed small budget Bs = 60,000 nodes (plain bottom-up completes size 7 at 41.6k nodes, size 8 needs 167k).
- W2: 8-bit integer ops (14 primitives of fork_az/pc, same leaves). Worlds U8 (unary 8 bit), B4 (binary 4 bit), T3 (ternary 3 bit). Strict judge = fork_az/pe judge (exhaustive at 8 bit, wide check, saturating AND masked-shift rule).
- W3 (string/list): only attempted if W1 and W2 are done; stated plainly if not.

## Arms (same engine, same Bs, same held-out tasks)
PLAIN-EXACT (true size-ordered enumeration, counted from the exhaustive ladder), PLAIN-AGENDA (same engine as the nets, score = -size), HAND (score = -(size + 0.2*hamming to target) fixed now), RANDOM-NET (untrained, same architecture), SHUFFLED-NET (trained by the same loop with labels permuted), LEARNED (expert iteration, retrained every round), FROZEN (trained once at round 1, never retrained), ORACLE-TRAINED (trained on the optimal programs of the ladder; an upper bound for the net, NOT a result).

## Lines (a line passes only if it passes as written; no change after seeing numbers; any change is listed as a change)
- Z1 (main, by round 4): on the HARD set, LEARNED solves >= 2x the best of {PLAIN-EXACT, PLAIN-AGENDA, HAND}, AND the difference is >= 24 tasks (10 points of 240), AND the paired bootstrap 95% lower bound of the difference is > 0, AND LEARNED beats RANDOM-NET and SHUFFLED-NET by the same margins (>= 24 tasks, lower bound > 0).
- Z2 (frontier): frontier = largest size level with solve rate >= 50% (of 60). LEARNED frontier grows >= 1 level per 2 rounds (so >= +3 levels over rounds 1..6 counted from round 0 = the untrained start), and RANDOM-NET/SHUFFLED/FROZEN do not grow that much.
- Z3 (retraining matters): LEARNED hard-set count at round 6 >= FROZEN + 12 tasks with paired lower bound > 0.
- Z4 (W2): >= 3 of the 10 previously unreachable tasks (parity popc rev clp2 flp2 invgray absdu selnz clamp med3) solved by LEARNED at the fixed W2 budget, strict judge, none of them solved by PLAIN/RANDOM-NET/SHUFFLED at that budget.
- Z5 (curve): report nodes per solution, frontier vs round and vs cumulative compute, fits linear / exponential / saturating (AICc). No pass line; plain words. "Exponential" is claimed ONLY if the exponential fit beats linear and saturating on held-out rounds.
- Early stop: after round 4, if LEARNED on HARD is < 1.3x best plain AND within 12 tasks of RANDOM-NET, stop W1 and report FAIL.
- Honesty: any task counted solved must pass the exact judge. Easy-set numbers are always shown too, so a gain on easy tasks only is visible.
