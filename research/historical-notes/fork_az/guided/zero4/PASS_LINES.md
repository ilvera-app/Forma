# ZERO4 PASS LINES (written 2026-12-08 BEFORE any zero4 number; only the engine speed was measured: 50k-300k nodes take 0.2-8 s)
World: integer, 3 sub-worlds as in zero2/zero3: U8 (1 input x 8 bit, 256 points), B4 (2 inputs x 4 bit, 256 points), T3 (3 inputs x 3 bit, 512 points). Exhaustive domain, so every task behaviour is exact.
Ops (smaller than zero2): unary neg not, shl/shr by CONSTANT k (so saturating and masked shifts agree), binary and or xor add sub slt sltu min max (signed). No mul, no andn, no sar, no variable shifts. (select = and/or/xor/min/max forms; no ternary op.)
Search: bottom-up, dedupe by behaviour, agenda (best-first), MIXED expansion (half size order, half net order). Node = one candidate evaluation. Budgets: BS=100,000 nodes per task (self-play small), BBIG=300,000 (re-solve of failures), BN=1,000,000 (named tricks).
Task source FIXED: random expressions, 5..14 ops, uniform, 3 worlds. TEST: 192 random expressions, generator ops 6..13 (24 per level), exact-behaviour excluded from all training, from the 40 trick behaviours, and from each other. All numbers: of 192.
Arms: learned (retrained each round on own verified solutions, replay), plain (size order), HAND (size+0.2*hamming), HAND+mix, random net+mix, frozen (round-1 net), shuffled labels. Runs: FIXED seed 0, FIXED seed 1, CURRICULUM seed 0 (tasks = one op added on top of a solved program at the current frontier). 12 rounds minimum.
Lines:
- P1 (main): at round 12, BOTH fixed seeds: learned >= 1.5 x best of {plain, HAND, HAND+mix, random-net+mix} (same budget), paired bootstrap lower bound of the difference > 0. Also reported: same on the subset that plain misses (P1b, no separate pass).
- P2 (bit tricks): >= 3 of the 8 named tricks parity popc rev clp2 flp2 invgray absdu selnz strict-solved (wide judge, both shift rules) by a learned net at BN, by round 12, and >= 2 more than plain at the same BN. clamp and med3 are reported but NOT counted: with min/max as primitives they are 2 and 4 ops (trivial).
- P3 (no collapse): in every round of every run, self-play solved (small+frontier) >= 15% of the 100 tasks; learned held-out never drops by more than 20 (of 192) from one round to the next after round 3.
- P4 (retraining matters): at rounds 8 and 12 both fixed seeds: learned >= frozen + 12 and >= shuffled + 12.
- P5 (curriculum): at round 12 curriculum learned >= fixed learned (mean of 2 seeds) + 12, paired bootstrap lower bound > 0. Else "curriculum not better".
- P6 (frontier grows): frontier F50 (largest generator-size level with >= 50% of its 24 tasks solved) at round 12 >= F50 at round 4 + 1 in both fixed seeds, and controls (frozen, shuffled) do not. "Exponential" is claimed only if the exponential AICc fit beats linear and saturating for both seeds; otherwise the words are "not exponential".
- P7 (judge): 0 programs fail the independent scalar re-check over the full domain; every named trick claim passes the wide judge (8/16/32/64 bit or the trick's own width, both shift rules).
- Early stop: a run whose learned held-out at round 4 is < plain - 10 and < random-net: reported and continued only to round 6.
Never rounded: a miss is a FAIL.
