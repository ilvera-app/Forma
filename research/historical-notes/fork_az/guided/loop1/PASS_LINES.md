# LOOP1 pass lines (written BEFORE any result)
Setup: new self-contained code in this folder (python + numpy, exact integer evaluators). Judges: own exact evaluator (python ints, any width) and the wide judge fork_az/pe/pelib.py (5 widths, both shift rules) run on the UNROLLED flat program. Exhaustive at <= 16 bits (1 input), random + adversarial at 32/64 (and 128/256 with own evaluator).
Language aid (human-written, counted as aid): DO(step, levels) with level index j; constant generators S, (1<<S)-1, FULL//((1<<S)+1); shifts by S or by 1.
## Part 2: search with DO available
- L2a: hard tricks (parity popc rev clp2 flp2 invgray absdu selnz) found by search at width 8 AND the identical program exactly correct at 16, 32, 64 (both judges): >= 3 of 8 on BOTH seeds.
- L2b: nodes per task flat across searched width 8/16/32/64: max/min <= 3 for each solved task.
- Controls (run first): flat language (no DO, per-width constants) same enumerator: expected to stall; a deliberately wrong program must be rejected by both judges.
## Part 3: learning the loop (induction from flat programs of widths 2,4,8)
- L3a: induced program exactly correct at 16, 32, 64 for >= 4 of 6 families (both seeds counted only where randomness exists).
- Controls: no-generalisation (flat program at 8 used at 16) must fail; random induction (random skeleton/formulas) must fail; induction from ONE width must fail on most families (if it succeeds I report it).
## Part 4: self-driven ladder
- L4: reach (log2 width) rises by 1 each round for >= 4 consecutive rounds with roughly constant nodes (max/min nodes of induced rounds <= 3); fits of log2(width) vs round: linear / exponential / saturating (AICc) reported.
## Part 5: >= 3 families outside bit tricks (list domain: prefix sum, running max, butterfly all-reduce, bitonic merge, NTT butterflies mod 257, list reverse) induced from n=2,4,8 and exactly correct at n=16,32,64.
## Part 6: aid table; discovered parameter formulas (enumeration over arithmetic of j, L, w) vs hand-given library: same success count wanted, else report.
A failure is reported as a failure. No rounding up.
