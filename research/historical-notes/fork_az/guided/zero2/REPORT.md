# ZERO2 REPORT (2026-12-08). Short, plain words. Pass lines: PASS_LINES.md (written before any guided number).

## One line
In the exact boolean world, self-learning WORKS: a search guide that is retrained on its own checked solutions climbs from nothing to far above every control, in 2 seeds. It is not exponential: it is an S-curve (fast rounds 3-8, then slower). In the integer bit-trick world I only got 2 rounds (each ~38 min): no result yet, and none of the 10 hard bit tricks fell. String world: not built.

## Answer to "why did self-learning not work before"
Before, we tested libraries, macros, curricula and pickers. We never tested a LEARNED SEARCH GUIDE retrained on the search's own checked results (expert iteration) at equal node budget. Here it works, in a CLOSED world with a perfect judge. Proof in this report: same engine, same node budget, same held-out tasks; controls with the same net but wrong/untrained/frozen learn nothing. So the real-code failure is about the OPEN world (no perfect judge, the proposer does not know what people want, real code is ~100 nodes), not about "self-learning cannot compound".

## What was built (fork_az/guided/zero2/)
- zs.py: native-style exact engine in numpy. Agenda search: take the next best stored value, combine it with all already-taken values, drop duplicates by behaviour, check target. A "node" = one candidate evaluation, counted the same for every arm.
- Guide = small net (2 hidden layers) that sees the behaviour of a stored value, the TARGET table, and size. Two heads: "is this value part of the solution" (policy) and "size to go" (value). Trained on the search's own found programs (positives = parts of the found solution; negatives = other stored values, including ones the guide chose to take).
- w1.py: expert-iteration loop. Round r: propose 240 random tasks (random expressions, never equal to a test function) -> solve with the current guide at the small budget; tasks it fails go to a 5x bigger budget (the frontier) -> train on all found solutions (replay of all rounds) -> evaluate on held-out tasks at the SMALL fixed budget. ~2-4 min per round (boolean). w2.py = same for integer ops (U8, B4, T3 of fork_az/pc). All resumable (state_*.pkl), progress_w1_a.md / progress_w1_c.md / progress_w2_b.md per round.
- Test set W1: 60 functions per exact minimum size 5..12 from the exhaustive ladder (480 tasks), plus 13 and 14 (60 each, ladder to size 14 = 46M functions, fresh C run). Fixed budget Bs = 60,000 nodes (true plain enumeration finishes size 7 at 41.6k nodes and size 8 needs 167k). HARD = sizes 9-12 (240 tasks). Judge: exact 64-bit table + independent python re-evaluation of every printed program: 0 bad in every arm of every round.

## Controls (same engine, same budget, same tasks)
PLAIN-EXACT (counted from the ladder), PLAIN-AGENDA (score = -size), HAND (score = -(size + 0.2*hamming to target), fixed before results; it is a STRONG baseline), RANDOM-NET (untrained), SHUFFLED (trained by the same loop on the same data with labels permuted), FROZEN (trained once at round 1), ORACLE-TRAINED (trained on the optimal programs of the ladder: upper-bound probe, not a result).

## W1 results, per round (HARD solved of 240 / EASY solved of 240; budget 60k nodes)
Baselines: plain-exact 0 hard / ~189 easy (frontier 7). plain-agenda 10/172. HAND 96/208 (frontier 10). random-net 0/8.
| round | learned seed0 | learned seed1 | learned+value-head s0 | frozen | shuffled | oracle-trained | frontier s0/s1 |
|---|---|---|---|---|---|---|---|
| 1 | 5/51 | 5/52 | 6/48 | 5/51 | 2/29 | 65/165 | 4/5 |
| 2 | 12/74 | 22/72 | 11/67 | 5/51 | 1/23 | 132/230 | 5/5 |
| 3 | 34/114 | 35/93 | 32/99 | 5/51 | 2/26 | 138/235 | 5/5 |
| 4 | 37/124 | 37/103 | 31/105 | 5/51 | 1/16 | 138/238 | 7/5 |
| 5 | 72/165 | 62/150 | 55/152 | 5/51 | 3/19 | 144/239 | 7/7 |
| 6 | 97/192 | 105/191 | 82/179 | 5/51 | 1/15 | 149/240 | 9/10 |
| 7 | 120/207 | 116/216 | 98/193 | 5/51 | 0/18 | 145/236 | 11/9 |
| 8 | 144/224 | 143/231 | 123/215 | 5/51 | 0/15 | 140/238 | 11/11 |
| 9 | 150/229 | 153/232 | 127/218 | 5/51 | 0/20 | 148/237 | 11/12 |
| 10 | 158/232 | 164/236 | 123/215 | 5/51 | 1/13 | 143/238 | 11/12 |
| 11 | 168/234 | 168/234 | 151/225 | 5/51 | 0/18 | 158/237 | 12/12 |
| 12 | 169/234 | 177/238 | 146/229 | 5/51 | 0/20 | 145/237 | 12/12 |
| 13 | 183/236 | 187/238 | 159/232 | 5/51 | 0/11 | 144/239 | 12/12 |
| 14 | 186/236 | 196/237 | 154/231 | 5/51 | 0/13 | 152/239 | 12/12 |
| 15 | 194/236 | 187/239 | 170/232 | 5/51 | 0/14 | 146/237 | 12/12 |
| 16 | 205/237 | 187/236 | 186/235 | 5/51 | 0/14 | 150/238 | 12/12 |
Frontier = largest size level with >= 30 of 60 solved (test tops out at 12). Beyond the test top (extra levels 13/14, 60 each, final nets): learned solves 35/27 (seed 0) and 37/23 (seed 1) of 60 at 60k nodes; HAND 8/2; plain, random-net, shuffled, frozen: 0/0. At 240k nodes learned 50/43 and 48/35; HAND 14/4. So the frontier at 60k nodes is size 13 for learned, 10 for HAND, 7 for plain enumeration. Round 16, seed 0, paired bootstrap on HARD: +109 [92,126] over HAND; +200 over frozen; +205 over shuffled; +55 [39,71] over the oracle-trained net.

## Pass lines (as written, no change)
- Z1 (by round 4, >= 2x best plain, >= +24, lower bound > 0, beats random/shuffled by same margin): FAIL as written. Round 4: 37 vs HAND 96. Late: learned passes 1.5x over HAND at round 8 in both seeds (144, 143 vs 96; lower bound +30). The full "2x" (>= 192) is reached by seed 0 at rounds 15-16 (194, 205; +98, +109, lower bounds > 0) but NOT stably by seed 1 (196 at round 14, then 187, 187; 187/96 = 1.95). So: 2x is met in 1 of 2 seeds, late. Beats RANDOM-NET and SHUFFLED by > 180 tasks in every round after 3.
- Z2 (frontier +1 level per 2 rounds, controls do not grow): PASS up to the test ceiling: from 6 (round-0 guide) to 9 / 10 at round 6 (+3 / +4), 11-12 by round 8-11, then 13 on the extra levels. Frozen, shuffled, random: stay at 4-5.
- Z3 (retraining matters, round 6 learned >= frozen + 12): PASS (+92 [76,107]; frozen never moves, it stays at its round-1 level 5).
- Z4 (>= 3 of the 10 hard bit tricks, strict judge): FAIL / NOT TESTED ENOUGH. See W2.
- Z5 curve: see below. No pass line.
- Early stop (round 4 < 1.3x plain AND within 12 of random-net): not triggered (learned is 37 above random-net, which is 0).

## Curve (HARD count vs round, both seeds)
Seed 0: 5, 12, 34, 37, 72, 97, 120, 144, 150, 158, 168, 169, 183, 186, 194, 205. Seed 1: 5, 22, 35, 37, 62, 105, 116, 143, 153, 164, 168, 177, 187, 196, 187, 187.
- Shape: slow start (rounds 1-2), steep (+25 per round, rounds 3-8), then ~ +6 per round. S-curve.
- Fits (AICc, lower is better): linear 94 / 99 (seed 0 / seed 1); saturating 100 / 101; exponential 136 / 135. EXPONENTIAL IS NOT SUPPORTED; the fits cannot separate linear from saturating well, because the test has a ceiling of 240 and the round-count is 16.
- Vs compute: self-play search nodes (upper bound, 240 tasks at 60k + failures at 300k) were 39M in round 1, ~20-35M per round later, 585M cumulative at round 16 (net training and evaluation are small next to that). Nodes per solved test task fell from ~11,500 (rounds 2-8) to ~6,300 (round 16).
- Problem seen: my task proposer is fixed (random expressions of size 6-26). Late rounds solve 220 of 240 tasks at the small budget, so few frontier tasks remain (8-12). The curve flattening is partly a weak curriculum, not a proof of a ceiling. A proposer that makes harder tasks as the guide improves is the obvious next step (untested).

## Findings that matter
1. Pure self-play from zero works only after a slow start. In round 1-2 the net is WORSE than plain size order (5 hard vs 10); it recovers because the big-budget re-solve of failed tasks keeps producing larger solved examples (selfplay frontier dag size grew 4.5 -> 15).
2. The shuffled-label net and the frozen net stay at zero: so the gain is real information in the labels AND it needs the retraining loop (not a lucky net).
3. The oracle-trained net (optimal programs) plateaus at ~145 hard while the self-trained net passes it (205 / 187). I did not find out why (guesses, untested: on-policy data from the guide's own search matters more than label quality; the oracle arm sees only 240 tasks of sizes 5-12 per round).
4. The value head ("size to go") does not help: learned+value is equal or lower than the policy alone.
5. HAND (distance to target) is a very strong guide in this world: about 10x the plain search. Any claim must be against HAND, not only against plain enumeration.

## W2 (integer bit tricks) - what I actually got
- Worlds U8 / B4 / T3 of fork_az/pc, same 14 ops, 240 random held-out tasks (random expressions, many reduce to small functions: plain solves 104, HAND 109, HAND+size mix 123, mixed random-net 78) and the 10 named hard tasks (parity popc rev clp2 flp2 invgray absdu selnz clamp med3), strict judge of fork_az/pe (exhaustive at 8 bit, masked-shift check). Budget 200k nodes (600k-1M for the named tasks).
- Run 1, pure self-play (progress_w2_a_PURE_collapsed.md): round 1 net 20/240 (worse than plain 104); round 2 self-play solved only 13 of 240 tasks, so the data dried up. COLLAPSE. I stopped it.
- Run 2 (change made AFTER seeing run 1, listed here): half of the expansions come from the plain size order, half from the net ("mix", the same for HAND+size and random-net controls). Round 1: 84, round 2: 97 / 240 (shuffled 85, frozen 84, plain 104, HAND+mix 123). On the 136 tasks plain misses: learned 2 -> 11, HAND+mix 23. 0 of the 10 named tasks found by any arm (no strict solve). Only 2 rounds were run (38 min per round; the net is slow on 256-lane vectors). The shape (84 -> 97) looks like W1 round 1-2 but 2 rounds prove nothing. Z4 = FAIL (0 of 10).
- Resume with: `python w2.py 8 b` in fork_az/guided/zero2 (state_w2_b.pkl).
- Honest guess, untested: the 5+ op bit tricks need 8-20 ops; the W1 guide went from sizes ~5 to 14 in 16 rounds, so W2 needs many more rounds and a faster net, and the proposer here makes tasks that are mostly easy.

## Not done / limits (plain)
- W3 (string/list world): not built. No time left after W2 cost.
- Only 2 seeds in W1, 1 run in W2. W1 "mix" variant (net + size order) was written but not run.
- Test tasks are random functions of a given exact size. Training tasks are random expressions. No test function was ever a training target (exact check), but both are "random circuits": this says nothing about functions humans want.
- The 85% CPU rule: ran 3 worker processes at BelowNormal; other helpers were also on the PC; one run died once with a MemoryError (system memory) and was resumed from its checkpoint (retry code added). No changes to e2e, pv4, night*, fork_az/work, Lean, Ilvera OS.
- Every number comes from my scripts. I looked at examples: judge re-evaluation of every printed program, 0 mismatch. I did not hand-read the learned programs.

## What this means for real code (proposal, untested)
Self-learning compounds where (a) the judge is perfect and free, (b) the task source can make tasks as hard as the learner can almost solve, (c) a solution is small enough to be found by search at all (here <= 14 nodes). Real code fails all three: the judge is tests (leaky), the proposer cannot know what people want, real functions have ~100 nodes. A bridge that could work: keep the exact closed core and make the OPEN part a task source with an exact check: (1) str2 scaffold landscape: real functions cut into small exact pieces (<= 12 nodes) whose behaviour is checked by running them (a perfect judge for the piece), (2) use these pieces as the task stream with the same loop, guide sees the target behaviour vectors, (3) test transfer: after N rounds, how many whole real functions are rebuilt from pieces at a fixed node budget vs HAND and plain. R5 test 3 (guided vs plain at equal budget on held-out tasks) is now RUN for the boolean world: yes, large win; for string/integer worlds it is still open.

## Files
PASS_LINES.md, zs.py (engine, net), zlib2.py / w2lib.py (runner, judges), w1.py / w1_v1.py (loop; v1 = the version that produced runs a and c), w2.py, w1_ext.py, analyze_w1.py, state_w1_a.pkl (seed 0), state_w1_c.pkl (seed 1), state_w2_b.pkl, progress_w1_a.md, progress_w1_c.md, progress_w2_a.md, progress_w2_a_PURE_collapsed.md, progress_w2_b.md, ext_a.log / ext_c.log (levels 13-14), ladder12.bin / ladder14.bin (exhaustive ladder; ladder14.bin is 830 MB, can be deleted).
