time: 2026-12-08T19:56:44.778Z
source: agent-a1d4d4dd5c65b58c8.jsonl
(helper output, saved verbatim; not owner text)

ZERO4 is finished. The integer world got 12 rounds in 3 runs (fixed seed 0, fixed seed 1, curriculum seed 0). The main pass line FAILED and 0 of the 8 hard bit tricks fell. The full report with per-round tables is in C:\Users\ilver\Desktop\AI\fork_az\guided\zero4\REPORT.md. The pass lines, written before any result, are in PASS_LINES.md in the same folder. Milestone lines are in fork_az/MASTER.md section 6.

**Setup**
- Ops: neg, not, shifts by constants only (so saturating and masked shifts agree), and, or, xor, add, sub, slt, sltu, min, max. No mul, andn, sar, variable shifts or ternary select.
- Worlds: U8, B4 and T3, all exhaustive, so every task behaviour is exact.
- Search: bottom-up with behaviour dedupe and mixed expansion (half size order, half net order). The budget is 100,000 nodes per task, 300,000 for re-solving failures and 1,000,000 for the named tricks.
- Task source: random expressions of 5 to 14 ops, 100 self-play tasks per round, retrained each round on its own verified solutions.
- Held-out test: 192 random expressions, none equal to a training task or a named trick.
- Judges: every solution is re-checked by an independent scalar evaluator over the full domain, with 0 bad in every run and baseline. Named tricks go through the wide judge (trick width, 8/16/32/64 bit, both shift rules).
- The curriculum variant builds each task by adding one op to a solved program at the current frontier.

**Numbers (solved of 192, held-out)**
- Baselines at equal budget: plain 68, HAND 81, HAND+mix 82, random net 43. At 4x budget: plain 87, HAND+mix 102.
- Learned, round 12: fixed seed 0 gets 84, fixed seed 1 gets 79, curriculum gets 73.
- The fixed runs peaked at 87 (round 10) and 84 (rounds 8 and 9).
- Rounds 1 to 3 were below plain (51 to 60), then it jumped at rounds 4 to 6. Learned beats plain at round 12 by +16 [6,26] and +11 [1,21], and ties HAND+mix.

**Pass lines**
- **P1, learned at least 1.5x the best baseline (123): FAIL.** The two fixed seeds got 1.02x and 0.96x. Against HAND+mix the differences are +2 [-9,13] and -3 [-13,6]. On the 124 tasks plain misses, learned solved 22 and 19, and HAND+mix 18.
- **P2, at least 3 of the 8 hard tricks: FAIL, 0 of 8.** The 8 are parity, popc, rev, clp2, flp2, invgray, absdu and selnz. None fell in any run at rounds 4, 8 or 12 with 1,000,000 nodes. clamp and med3 do fall, but they are 3 and 4 ops because min/max are primitives, so I did not count them.
- **P3, no collapse: PASS.** Self-play solved at least 20% of tasks in every round, and the largest drop of the held-out count after round 3 was 6.
- **P4, retraining matters: PASS.**
  - At round 12 learned beats frozen by +33 and +28, and shuffled labels by +35 and +28.
  - Frozen stays at 51 and shuffled labels learn nothing.
- **P5, curriculum at least fixed + 12: FAIL.** It is worse: -8.5 [-16.5,-0.5], and its frontier only went from 3 to 6 ops. It has one seed.
- **P6, frontier growth and exponential:** the size-level frontier is already 13 (the cap) at round 4, and HAND has 13 too, so it shows nothing about growth. The curve fits (AICc over linear, exponential and saturating) pick saturating in all 3 runs. In 300 bootstrap refits per run, exponential never wins. The fitted limit is about 78 to 90 of 192, so the curve is not exponential.
- **P7, judge: PASS.**

**Named tricks**
- Of the 40-trick list at 1,000,000 nodes, plain strict-solves 22, HAND+mix 23, and learned 22 to 25. The learned net is not better at the tricks.
- The ones that fall are small, with costs equal to or below the textbook. min, max, clamp and med3 come out cheaper only because min/max are primitives, which is an op-set artefact and not a discovery.
- Learned costs more than the textbook on maskthru, smearr, times7, bsel, maj and avgf.
- Only learned found avgf (5 ops against the textbook 4); maj was also found by HAND+mix.

**Why it stalls**
- Self-play solutions stay tiny, with a largest of 3 to 9 ops and a mean of 2 to 3.
- The budget of 100,000 nodes reaches only about 100 expansions, so no hard examples enter the training data. This is a guess that fits the numbers. I did not test a larger budget.

**Limits**
- Test tasks are random expressions, and most solved ones are small.
- Self-play compute is not counted; only the per-task node budget is equal.
- There is 1 curriculum seed, and I did not run a larger budget, 16 or 32-bit search, or a task source aimed at the tricks.
- Rounds took 6 to 29 minutes per run (the machine was shared with other helpers). I used 3 pool workers at BelowNormal and under 1 GB per worker. Nothing outside zero4/ changed except the MASTER.md lines.

**Code and logs in the same folder:** zs4.py (engine), z4.py (loop), z4common.py, judge4.py, base4.py, analyze4.py, final4.py, progress_fixed0.md, progress_fixed1.md, progress_curr0.md, progress_base.md, base4.pkl and state_*.pkl.
