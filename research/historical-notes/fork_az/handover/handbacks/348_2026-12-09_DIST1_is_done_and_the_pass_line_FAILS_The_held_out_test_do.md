time: 2026-12-09T04:06:45.124Z
source: agent-a0f6becafbdc2519a.jsonl
(helper output, saved verbatim; not owner text)

DIST1 is done, and the pass line FAILS. The held-out test does not reproduce the strong-guide gain ADAPT1 saw. The full report is in C:\Users\ilver\Desktop\AI\fork_az\guided\dist1\REPORT.md. Pass lines are in PASS_LINES.md, written before any number. I appended one milestone line to MASTER.md section 6.

**Setup**
- The search engine is a copy of the ZERO3/ADAPT1 loop. With no bonus it gives the same solved tasks and node counts as the original. Every solution was re-checked by the exact judge, with 0 bad anywhere.
- I split the 120 tasks of sizes 13-14 into halves A and B. Seed 0 picks the weight on A and tests on B; seed 1 does the reverse. The two seeds therefore have different, disjoint test draws, and no weight was picked on its own test half.
- The "strong guide" is the round-24 net (91/120 with mixed expansion, as before). The "weak guide" is the round-1 net.
- Baselines at equal nodes on the 120 hard tasks: plain 0, HAND 10, HAND+mix 6, net alone (no mixing) 97, net+mix 91, pure distance with no net 21.

**Main result (strong guide, 60 test tasks per seed)**
- The weight picked on the tuning half gave +4 [-3,+10] (seed 0) and +2 [-3,+8] (seed 1) over net+mix. The line was +10 with the interval above 0 in both seeds. Verdict: FAIL.
- Against the net alone without mixing, the picks gave +2 and -2.
- Weight curve on all 120: 0 gives 91, 0.05 gives 97, 0.1 gives 98, 0.2 gives 93, 0.5 gives 71, 1 gives 58, 2 gives 48.
- The shapes did no better. Rank-based, relative-to-best, progress, symmetric and partial-table (distance on 48, 32 or 16 of 64 bits) all stayed between -4 and +5 of 60. Partial tables work almost as well as full ones.

**Weak guide**
- The picked bonus gives +21 [+14,+29] and +16 [+7,+24] of 60. Pure distance with no net gives +24 and +19. So the gain is the old HAND trick and the net adds nothing.

**Controls and ablations**
- Shuffled-target distance gives nothing on the strong guide (-2 and -1), so the real target distance is what helps (D3 passes).
- Distance to the complement only (a mirror of the same signal) hurts at small weights.
- On the strong guide the bonus substitutes for the policy-only order rather than adding to it: net+mix+bonus 98, net alone 97, net alone+bonus 98.
- Cost is small. The distance is a popcount and takes about 4-5% of wall time. Wall per node was 5.05 µs with the bonus and 5.27 µs without.

**Easy and medium bands (strong guide, no tuning on them)**
- Sizes 5-8: 240 of 240 with and without the bonus.
- Sizes 9-12: 215 without the bonus, 230 with it (+15 [+8,+23] of 240).

**Self-play training with the bonus** (24 rounds, weight 0.1, 2 seeds; seed 0 is compared with the old ZERO3 F0, seed 1 with a fresh baseline run using the same code)

| round | seed 0 bonus | seed 0 base | seed 1 bonus | seed 1 base |
|---|---|---|---|---|
| 8 | 293 | 256 | 281 | 200 |
| 24 | 330 | 306 | 312 | 289 |

- Hard solved of 360. The early curve is clearly higher, and the last round is +24 [+11,+37] and +23 [+7,+39].
- The saturating fit wins in all four runs; exponential loses. The ceiling is not clearly lifted: the fitted asymptotes disagree between seeds (323 vs 308 in seed 0, 305 vs 315 in seed 1).
- The same net tested without the bonus gains only +6 in seed 0 and +20 in seed 1, so most of the end gain is the bonus at test time, not a better net.

**Integer world (240 random expressions, 300k nodes)**
- The Hamming bonus gives +16 [+6,+26] over the net. HAND with weight 1.0 and no net gives +15, so the net adds nothing there either.
- Net plus bonus cracks 0 of 8 hard tricks at 16M nodes.
- New finding: plain HAND with weight 1, 2 or 5 and no net strict-solves `invgray` at about 1.7M nodes. ZERO5 only tried weight 0.2. The program is exact on the 8-bit world but uses width-8 constants (strict True, generalisation to other widths False). The other 7 tricks were not solved by any arm.

**Failure analysis**
- Strong-guide failures sit at distance 1-2 (20 of 29 without the bonus, 17 of 22 with it). A closeness bonus cannot fix a near-miss; the last 1-2 bits need an exact piece.
- Weak-guide failures get stuck at distances 2, 4 and 8. Large weights follow distance into local pockets.

**Pass lines**
- D1 (+10 of 60 on the hard test, both seeds): FAIL.
- D2 (not worse on easy and medium): pass.
- D3 (real beats shuffled): pass.
- D4 (cost): reported, small.
- D5 (training loop): FAIL as written. The last-round line is met in both seeds, but the higher asymptote holds in seed 0 only.
- D6 (integer): FAIL as written. +12 is met, but no net+bonus arm cracks a hard trick (only the no-net heavy HAND does).

**Limits**
- Only 60 test tasks per seed, so the intervals are about ±6.
- The two seeds are disjoint halves of the same 120 tasks, so they are different draws but not independent of each other.
- The training weight 0.1 was picked on sizes 13-14, which sit inside the training-loop test set (a mild leak).
- The HAND weights 1, 2 and 5 were tried on the 8 tricks themselves, with no held-out set.
- There is one net family and 2 training seeds. Seed 0 is compared with the old ZERO3 F0 run (older code path, identical search at weight 0).

**Resources**
- Processes ran BelowNormal, at most 2 at a time, each under 3 GB. No money was spent and no other folders or the Lean kernel were touched.
- A hidden slowdown (OpenBLAS threads fighting each other, about 10x slower) was fixed by forcing 1 thread via the environment.
- Nothing of mine is still running.

**Files** (all under C:\Users\ilver\Desktop\AI\fork_az\guided\dist1)
- REPORT.md, PASS_LINES.md
- dsearch.py (search engine with the bonus), train1.py (training loop)
- exp1.py, exp2.py, analyze1.py, analyze_fail.py, analyze_train.py, cmp_train.py
- an_HARD_late.txt, an_WEAK_early.txt, an_fail.txt, an_train.txt, res_*.json, progress_D0.*.md
- int\ (C engine copy with the bonus, tricks_d.py, analyze_int.py, an_int_m0.txt, res_int_m0.json, logs)
