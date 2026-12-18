time: 2026-12-08T09:44:29.815Z
source: agent-ac02cd077b7306adb.jsonl
(helper output, saved verbatim; not owner text)

ZERO2 is done for the boolean world and only partly done for the integer world. Full report with the per-round table: C:\Users\ilver\Desktop\AI\fork_az\guided\zero2\REPORT.md (pass lines are in PASS_LINES.md there, written before any guided number). The string/list world (W3) was not built.

**Main answer.** A learned search guide, retrained each round on its own checked solutions, compounds in the exact boolean world. It beats every control at equal node budget, in 2 seeds. So the real-code failure is about the open world, not about self-learning being unable to compound. The cause, as far as I can tell: earlier tests used libraries, macros and pickers, never a learned guide retrained on its own verified search results.

**Boolean world (W1).** 6 variables, 60,000 nodes per task. Test = 60 functions per exact minimum size, from the exhaustive ladder. "Hard" = sizes 9-12, 240 tasks.
- **Controls at equal budget (hard / easy, of 240 each):**
  - Plain enumeration solves 0 hard and about 189 easy.
  - A fixed hand heuristic (size plus distance to the target table) solves 96 hard and 208 easy. This is a strong baseline.
  - An untrained net solves 0 hard. Shuffled-label and frozen nets stay near 0 hard.
- **Learned guide, hard tasks solved, rounds 1 / 4 / 8 / 16:**
  - Seed 0: 5 / 37 / 144 / 205.
  - Seed 1: 5 / 37 / 143 / 187.
  - Both seeds beat the hand heuristic by 1.5x from round 8. Round 16 seed 0 is +109 over it, with a 95% interval of [92, 126].
- **Frontier (largest size solved at 50%):** plain enumeration 7, hand heuristic 10, learned 13. At the 60,000-node budget on extra levels 13 and 14 (60 tasks each), seed 0 solves 35 and 27 of 60, and seed 1 solves 37 and 23. The hand heuristic solves 8 and 2. Plain, untrained, shuffled and frozen solve 0 and 0.
- **Judge:** every printed program was re-evaluated independently, with 0 mismatches.
- **Curve shape:** an S-curve. Slow in rounds 1-2, steep in rounds 3-8 (about +25 per round), then about +6 per round. The linear fit is best (AICc 94-99), saturating is close (100-101), and exponential is clearly worse (135-136). The curve is not exponential. It is capped by the 240-task test, and by a fixed task source that stops producing hard tasks as the guide improves.
- **Frontier growth and retraining:** the frontier grows at least 1 level per 2 rounds up to the test ceiling, and retraining matters (+92 over the frozen net at round 6).
- **Value head:** the "size to go" head does not help (equal or lower than the policy alone).
- **Oracle-trained net:** a net trained on the optimal programs plateaus at about 145 hard, below the self-trained net (205 and 187). I don't know why.

**Pass lines.** Four of the five checkable lines are summarised here; the Z4 integer-world line is covered under the integer world below.
- Z1 (by round 4, at least 2x the best plain-type arm): FAIL as written. At round 4 the guide solves 37 hard against 96 for the hand heuristic. It reaches 2x late, at rounds 15-16 in seed 0. Seed 1 peaks at 196 in round 14, then falls back to 187 (1.95x), so 2x is not stable there.
- Z2 (frontier grows 1 level per 2 rounds): PASS up to the test ceiling.
- Z3 (retraining beats frozen net): PASS.
- Z5 (curve fits): reported above, no pass line. Exponential is not supported.

**Integer world (W2).** Only 2 rounds, about 38 minutes each, so there is no result yet.
- Z4 FAILS: none of the 10 named bit tricks (parity, popcount, reverse, clp2, flp2, invgray, absdu, selnz, clamp, med3) fell to any arm.
- The pure self-play run collapsed. At round 2 it solved only 13 of 240 self-made tasks, so the training data dried up.
- I then changed the design after seeing that failure: half of the expansions follow the plain size order, half follow the net. That run went 84 to 97 of 240 held-out tasks over 2 rounds. Plain solved 104, and the hand heuristic with the same mix solved 123.
- The collapse run is saved as progress_w2_a_PURE_collapsed.md. To resume the second run: `python w2.py 8 b` in fork_az/guided/zero2.

**Limits.**
- Only 2 seeds in W1 and 1 run in W2.
- The task source is a fixed random-expression generator, and late rounds solve about 220 of 240 of its tasks at the small budget.
- A source that makes harder tasks as the guide improves is the obvious next step, and I did not test it.
- The W1 variant that mixes net order with size order was written but not run.
- One run died once on a system MemoryError and was resumed from its checkpoint.
- I stayed within the rules: at most 3 worker processes at below-normal priority, nothing touched in e2e, pv4, night*, fork_az/work, the Lean kernel or Ilvera OS, no money spent.
- ladder14.bin is 830 MB and can be deleted.

**Bridge to real code (proposal, untested).** The exact closed core stays. The open part becomes a task stream of small real-function pieces (12 nodes or fewer) from the str2 scaffold landscape, each with an exact run-check. Then measure how many whole real functions get rebuilt from those pieces at a fixed node budget, against the hand heuristic and plain enumeration. R5 test 3 (guided versus plain at equal node budget on held-out tasks) has now been run for the boolean world, with a large win. It is still open for string and integer worlds.
