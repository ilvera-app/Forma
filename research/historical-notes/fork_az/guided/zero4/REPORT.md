# ZERO4 REPORT (2026-12-08). Integer world, finished honestly. Short, plain words. Pass lines: PASS_LINES.md (written before any result).

## One line
In the integer world the self-taught search guide gets clearly better than plain search (+16 and +11 of 192, but only just clears the noise) and ties the hand rule. It does NOT reach the pass line (1.5x), it flattens after about round 6-8 (saturating curve, not exponential), the curriculum is worse than the fixed source, and 0 of the 8 hard bit tricks fall. No collapse this time.

## What was built (all in fork_az/guided/zero4/; zero2/zero3 untouched)
- New smaller op set: neg, not, shift left/right by a CONSTANT (so masked and saturating shifts agree), and, or, xor, add, sub, slt, sltu, min, max (signed). No mul/andn/sar/variable shifts.
- 3 worlds, exhaustive domain (so every behaviour is exact): U8 (1 input, 8 bit), B4 (2 x 4 bit), T3 (3 x 3 bit). Bottom-up search with behaviour dedupe, agenda, MIXED expansion (half size order, half net order). Node = one candidate. Budget 100,000 nodes per task (re-solve of failures 300,000; named tricks 1,000,000).
- Task source FIXED: random expressions, 5..14 ops. Test: 192 random expressions (generator size 6..13, 24 per size), exact-behaviour excluded from training, from the 40 tricks, and from each other. Rounds: 100 self-play tasks, retrain on all own verified solutions (replay), evaluate. 12 rounds, 3 runs: fixed seed 0, fixed seed 1, CURRICULUM seed 0. Controls: frozen (round-1 net), shuffled labels, plain, HAND, HAND+mix, random net, plain and HAND+mix at 4x budget.
- Judges: every solution re-checked by an independent scalar evaluator over the full domain (judge_bad = 0 in every round of every run, 0 in all baselines). Named tricks: wide judge (trick width 8/16/32/64 or its own width, BOTH shift rules, constant aliases tried).
- Rounds took 6-29 min per run (machine shared with other helpers).

## Baselines on the 192 held-out tasks (100k nodes)
plain 68, HAND 81, HAND+mix 82, random net+mix 43, plain at 4x budget 87, HAND+mix at 4x 102. Best baseline at equal budget = HAND+mix 82.

## Per-round table (solved of 192, held-out, learned net with mixed expansion)
| round | fixed s0 | fixed s1 | curriculum s0 | self-play solved /100 (s0 / s1 / curr) | frozen s0/s1/curr | shuffled s0/s1/curr |
|---|---|---|---|---|---|---|
| 1 | 51 | 51 | 49 | 40 / 45 / 68 | | |
| 2 | 54 | 53 | 56 | 25 / 20 / 20 | 51/51/49 | 49/51/52 |
| 3 | 57 | 60 | 67 | 25 / 32 / 28 | | |
| 4 | 71 | 72 | 67 | 31 / 32 / 46 | 51/51/49 | 48/51/54 |
| 5 | 73 | 76 | 79 | 41 / 43 / 53 | | |
| 6 | 85 | 81 | 80 | 46 / 47 / 54 | 51/51/49 | 50/52/50 |
| 7 | 80 | 82 | 76 | 42 / 46 / 54 | | |
| 8 | 83 | 84 | 77 | 49 / 40 / 55 | 51/51/49 | 49/50/46 |
| 9 | 86 | 84 | 76 | 46 / 44 / 41 | | |
| 10 | 87 | 82 | 76 | 47 / 54 / 60 | 51/51/49 | 49/49/48 |
| 11 | 85 | 80 | 79 | 46 / 56 / 52 | | |
| 12 | 84 | 79 | 73 | 55 / 42 / 56 | 51/51/49 | 49/51/49 |
(see progress_*.md for every line, per-size counts and mean solution size.) Frontier by generator size (largest size with >= 12 of 24 solved) is 13 from round 4 in every run, but HAND already has 13 and plain 10: this measure is too coarse and capped, so it shows nothing about growth. Mean DAG size of solved test tasks: 1.3 (round 1) to 2.5 (round 12) (HAND 2.2, plain 1.6). Largest solution found in self-play per round, fixed s0: 3,3,3,4,6,7,6,6,9,8,7,7.

## Pass lines (as written) and result
- P1 (round 12, both fixed seeds, learned >= 1.5x best baseline = 123): FAIL. 84 (1.02x) and 79 (0.96x). Paired bootstrap vs HAND+mix: +2 [-9,13] and -3 [-13,6]. Vs plain: +16 [6,26] and +11 [1,21]. On the 124 tasks plain misses: learned 22 / 19, HAND+mix 18 (no pass line, reported). Not above 4x-budget plain (87).
- P2 (>= 3 of the 8 hard tricks by learned, >= 2 more than plain): FAIL, 0 of 8 (parity, popc, rev, clp2, flp2, invgray, absdu, selnz) in all 3 runs at rounds 4, 8, 12 with 1,000,000 nodes. clamp and med3 fall (3 and 4 ops, not counted: min/max are primitives, textbook 10 and 16).
- P3 (no collapse): PASS. Self-play solved >= 20% every round in every run (round 2 low point 20-25%); largest drop of held-out after round 3: 5, 2, 6 (< 20). Earlier pure self-play collapse (zero2) did not happen with mixed expansion.
- P4 (retraining matters, rounds 8 and 12, both seeds): PASS. Round 12: learned minus frozen +33 / +28, minus shuffled +35 / +28 (round 8 similar, +32 / +33). Frozen never moves (51). Shuffled labels learn nothing.
- P5 (curriculum >= fixed + 12): FAIL, the opposite: round 12 curriculum 73 vs fixed mean 81.5: -8.5 [-16.5, -0.5]. Its frontier (largest op count it extends) grew only 3 to 6 in 12 rounds. Only 1 curriculum seed.
- P6 (frontier +1 level, controls do not): FAIL / NOT SHOWN: the size-level frontier is already 13 (cap) at round 4. Curve fits of learned count vs round (AICc, linear / exponential / saturating): fixed s0 47.7 / 53.0 / 38.9; s1 50.6 / 55.3 / 37.9; curriculum 50.0 / 54.3 / 35.3. Saturating wins in all three; in 300 bootstrap refits exponential never wins (0 of 300 in all runs), saturating wins 214-259, linear 41-86. Fitted limit about 90 / 84 / 78 of 192. Linear slope 2-3 per round, but it is the saturating shape (jump rounds 3-6, flat after). NOT exponential.
- P7 (judge): PASS. 0 bad programs everywhere; named claims all pass the wide judge.
- Early stop: not triggered (round 4: 71, 72, 67 vs plain 68).

## The named tricks (40-trick list, test only, never trained on) at 1,000,000 nodes
Strict (wide judge, both shift rules): plain 22 of 40, HAND+mix 23, learned 22-25 (fixed s0: 25 / 24 / 24 at rounds 4 / 8 / 12; fixed s1: 24 / 23 / 23; curriculum 22 / 24 / 23). So the learned net is not better at the tricks than plain search; the tricks that fall are the tiny ones (abs, sign, lowbit, clearlow, lowzero, maskthru, setlz, iszero, isneg, gray, smearl, smearr, times7, min, max, eq, ltmask, carry, cmp, bsel, clamp, ...). Only learned (not plain) found avgf and maj in some rounds (maj also by HAND+mix); avgf passes the judge at 5 ops vs textbook 4. Never fell in any arm: parity, popc, rev, clp2, flp2, invgray, absdu, selnz, ispow2 (found by plain, lost by learned at later rounds), clearrun, sdiv2, avgc, avgfs, addovf (round 4 s1 only).
Cost vs textbook DAG ops (fixed s0, round 12): cheaper only where min/max make it trivial: min/max 1 vs 5, clamp 3 vs 10, med3 4 vs 16 (the textbook formulas had no min/max); abs 2 vs 3 (max x (neg x)), sign 2 vs 4 (min (max -1 x) 1). Equal on lowbit, clearlow, iszero, isneg, gray, smearl, lowzero, setlz, eq, ltmask, carry, cmp. Worse than textbook: maskthru 3 vs 2, smearr 4 vs 2, times7 3 vs 2, bsel 5 vs 3, maj 5 vs 4, avgf 5 vs 4. None is a new discovery: with min/max as primitives "cheaper" is an artefact of the op set (I report it, I do not claim it).

## Why it stalls (found, partly tested)
- Self-play solutions stay tiny: largest 3-9 ops, mean 2-3. The search budget (100k nodes = only about 100 expanded values) never lets the net reach hard tasks, so the training data has no hard examples; the hard tricks need 6-16 ops. (Reason is a guess consistent with the numbers; I did not test a larger budget.)
- The shape matches the boolean world early phase (slow start, jump at rounds 4-6) but here it flattens at HAND level, not above it. HAND already uses the distance to the target, which is a strong guide; the net uses similar information.
- Curriculum: every new task is one op on top of a solved program, so tasks are often not harder than the solved ones and share their shapes; it grew its frontier slowly (3 to 6) and was below fixed on held-out tasks. One seed only, so seed risk is open.

## Limits / not done
- Test = random expressions only; most solved tasks have tiny solutions (mean 2.5 ops), so "held-out solved" mostly measures easy-but-not-trivial tasks. 124 of 192 are not solved by plain.
- Self-play compute is not counted in the comparison (equal NODE budget per task only; baselines at 4x shown).
- 1 curriculum seed, 2 fixed seeds; no larger budget run; no 16/32-bit search (wide judge only); no 'select' (ternary) op; no mul. Frontier measure by size level is capped and weak. Not tried: bigger budget for re-solve, task source targeted at the named tricks.
- Resources: 3 pool workers + 1 idle driver at BelowNormal, RAM under 1 GB per worker; nothing outside zero4/ changed except one line per milestone in fork_az/MASTER.md section 6. Disk fine (state_*.pkl 9-12 MB each).

## Files
PASS_LINES.md, zs4.py (engine + new op set), z4lib.py, z4common.py (tests, named tricks, judge glue), judge4.py (independent scalar judge, wide judge), base4.py (baselines), z4.py (loop), analyze4.py, final4.py, progress_fixed0.md, progress_fixed1.md, progress_curr0.md, progress_base.md, base4.pkl, state_*.pkl, mlog.py. Resume: `python z4.py N` (RUNS env var "fixed:0,fixed:1,curr:0").
