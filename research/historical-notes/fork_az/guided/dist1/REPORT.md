# DIST1 REPORT (2026-12-09). A FIXED distance bonus on the guide score. Short, plain words.
Pass lines were written first: PASS_LINES.md. Numbers: an_HARD_late.txt, an_WEAK_early.txt, an_fail.txt, an_train.txt, int/an_int_m0.txt.

## One line
The pass line FAILS. With the strong guide, on tasks never used to pick the weight, the bonus gives +4 [-3,+10] and +2 [-3,+8] of 60 on sizes 13-14 (line was +10, interval above 0, both seeds). The big gains from ADAPT1 are real only with the WEAK guide, and there the net adds nothing: distance alone (no net) is as good. In self-play training the bonus lifts the early curve a lot (+81 hard at round 8) and the end by about +20 of 360, but does not clearly lift the ceiling.

## How it was tested
- Engine: zero3/adapt1 search loop copied (dsearch.py). Checked first: with no bonus, same solved tasks and same node counts as zs.search. Boolean world, 60,000 nodes, every solution re-checked by the independent judge: 0 bad everywhere.
- Held-out design: the 120 tasks of sizes 13-14 (60 per size, test600.pkl) split in two halves A and B (30 per size each). Seed 0 = pick the weight on A, test on B. Seed 1 = pick on B, test on A. So the two seeds have different, disjoint test tasks and the weight is never picked on its test half. Same for the weak guide (sizes 9-11, 60 + 60 tasks). Easy (5-8) and medium (9-12) bands: no tuning, only "not worse".
- Strong guide = zero3 F0 round 24 net. Weak guide = round 1 net. Bonus = score minus w * Hamming distance of the stored value to the target (shapes below).
- 82 arms per guide (weights .05 .1 .2 .5 1 2; shapes; controls). Each took 15-30 s here after I fixed a hidden slowdown (numpy threads fighting each other, 10x slower; fixed by one thread).

## Controls and baselines FIRST (strong guide, sizes 13-14, 120 tasks, equal 60k nodes)
plain 0, plain+mix 0, HAND 10, HAND+mix 6, net alone (policy only, no mix) 97, net + mixed expansion 91 (ZERO3 baseline), pure distance greedy (no net) 21 (with mix) / 1 (without).
Weak guide (sizes 9-11, 120 tasks): plain 5, HAND 52, HAND+mix 50, net alone 3, net+mix 22, pure distance greedy (no net, mix) 65.

## Q1 Weight sweep, picked on tuning half, evaluated on test half (60 tasks each)
Strong guide, no bonus on test: net+mix 47 (seed 0) / 44 (seed 1). Bonus picked on tuning half (linear shape; 0.1 and 0.05 were picked):
| seed | picked | tune | TEST | vs net+mix | vs net alone (no mix) |
|---|---|---|---|---|---|
| 0 | lin 0.1 | 47 | 51 | +4 [-3,+10] | +2 [-5,+9] |
| 1 | lin 0.05 | 51 | 46 | +2 [-3,+8] | -2 [-10,+6] |
Weight curve on all 120 (lin): 0 -> 91, .05 97, .1 98, .2 93, .5 71, 1 58, 2 48. A small weight is a small help; a big weight kills the net.
Pass line D1 (+10 of 60, interval above 0, both seeds): FAIL. Even the best arm "picked by tuning among all shapes" gave -2 [-9,+5] and 0 [-5,+5] (picking the best of many arms on 60 tasks is noise).
Weak guide: picked lin gives +21 [+14,+29] and +16 [+7,+24] of 60 over net+mix. Real. But pure distance with NO net (greedy, mix) gives +24 [+17,+31] / +19 [+12,+26]: as good. So with the weak guide the gain is the old HAND trick; the net is not helping.

## Q2 Shapes (picked weight on tuning half, test half; vs net+mix, strong guide / weak guide)
- linear: +4, +2 / +21, +16
- rank-based: +3, -1 / +21, +18
- relative to best so far: +1, -4 / +21, +21
- only if better than sub-terms (progress): +1, +1 / +25, +23
- symmetric (min of d and 64-d): +4, +2 / +32, +22
- partial cube (distance on 48 of 64 table bits): +5, 0 / +20, +9 ; 32 bits: +5, 0 / +14, +13 ; 16 bits: +1, -2 / +7, -2
Partial tables work almost as well as the full table (48 bits is as good as 64 at the picked weights), so the bonus does not need the full intent. No shape reaches +10 on the strong guide. The symmetric one is best on the weak guide (a value near the negation is as good as one near the target; `not` is one op).
Integer world: Hamming on bits and numeric distance, see Q4.

## Q3 Arms, mixed expansion, training loop
- Bonus ADD or SUBSTITUTE? On the strong guide it SUBSTITUTES: net alone (no mix) 97; net+mix 91; net+mix+bonus 98; net alone + bonus 98 (lin .05) / 90 (.1) / 65 (.2). The bonus mostly repairs what mixing costs; on top of the best no-mix arm it adds about nothing. On the weak guide mixing is needed (no-mix + bonus 3) and the bonus adds +40.
- Easy sizes 5-8 (240): net+mix 240, with bonus 240 (all weights). Not worse (D2 ok). Medium 9-12 (240, no tuning on it): net+mix 215, net alone 225, bonus .05 / .1 / .2 = 226 / 230 / 230 (+15 [+8,+23] at 0.1). Better, not worse. HAND+mix: 94 (way worse).
- Cost (D4): distance is a popcount; it takes about 4-5% of the wall time. Wall per node 5.05 us with bonus vs 5.27 without. Solved tasks needed fewer nodes (median 10.3k vs 12.6k for tasks both solve). No real extra cost.
- Self-play training with the bonus in the guide (same loop as zero3 F, 24 rounds, weight 0.1, which was picked on the strong net on sizes 13-14: a small leak, the weight curve is flat from .05 to .1). Seed 0 vs ZERO3 F0; seed 1 vs a new baseline run with the same code and weight 0. Hard solved of 360 (test is the zero3 test):
| round | s0 bonus | s0 base | s1 bonus | s1 base |
|---|---|---|---|---|
| 1 | 156 | 30 | 147 | 27 |
| 4 | 227 | 174 | 240 | 128 |
| 8 | 293 | 256 | 281 | 200 |
| 16 | 311 | 296 | 298 | 270 |
| 24 | 330 | 306 | 312 | 289 |
Last round: +24 [+11,+37] (s0), +23 [+7,+39] (s1). Mean of the last 4 rounds: +22 [+11,+32] and +18 [+6,+31]. Round 8: +37 [+18,+57] and +81 [+61,+101]. On sizes 13-14 only: +8 [-2,+18] and +17 [+7,+28]; on 9-12: +16 [+6,+26] and +6 [-5,+17].
The same net tested WITHOUT the bonus: 312 vs 306 (+6 [-8,+20]) in s0, 309 vs 289 (+20 [+6,+34]) in s1. So most of the end gain is the bonus at test time, not a better net. Self-play solved per round: bonus 228-238 of 240 from round 9 on, base 220-229: nearly the same.
Curve fits (hard vs round, AICc): saturating wins in all four runs (linear and exponential lose by 40-70). Asymptote bonus s0 323 [319,328] vs F0 308 [297,322]; s1 305 [300,310] vs base 315 [295,344]. The seeds disagree. Verdict D5: early curve strongly lifted, end about +20, ceiling NOT shown lifted. Not exponential. Policy-only expansion without bonus (zero3 F0 at round 24: 322) is already near the bonus+mix end (330).

## Q4 Integer world (zero5 test: 240 random expressions, 300k nodes, mixed expansion, round-12 net main0, same C engine plus the bonus)
No bonus: net 90, HAND+mix 91. Bonus on net: Hamming on bits .05 / .1 / .2 / .5 / 1: 98 / 103 / 106 / 101 / 94. Numeric distance: 99 / 101 / 94 / 97 / 93. Both: 103 / 93. Shuffled-target Hamming: 91 / 87 (control: nothing). HAND with weight 1.0, NO net: 105; weight 0.1: 80.
Cross-fitted (halves by size level, 120 tasks each): Hamming picked 0.2 both times: +7 [0,+14] and +9 [+3,+16] vs net. On all 240: +16 [+6,+26] vs net. But HAND with weight 1 and no net is +15 [+5,+26] vs net, and ham-bonus minus that is +1 [-7,+9]: the net adds nothing here either. Numeric distance is weaker than bits.
Hard tricks (16M nodes, strict judge, both shift rules; wide-width generalisation reported as "gen"): net + Hamming bonus (.2, .5, 1.0): 0 of 8. net + numeric (.1): 0 of 8. HAND with weight 1.0, 2.0 and 5.0 and NO net: invgray strict-solved at 1.72M / 1.76M / 1.76M nodes (0.2 and 0.5: no). It is x xor all right shifts of x by 1..7, exact on the 8-bit world, strict True, gen False (it uses width-8 constants). The other 7 tricks: not solved in any arm (some hit the memory cap). So D6 as written (bonus net arm, 1 of 8): FAIL for the net. New and plain: a HAND weight 5x larger than ZERO5 used cracks one trick without any learning.

## Q5 Controls (strong guide, test halves, net+mix 47 / 44)
- Shuffled target (distance to a random other function): 45 and 43 (-2 [-7,+3], -1 [-5,+3]); at weight 1: 1 of 120. The real target distance is what helps (D3 ok: real is 5-10 above shuffled on the same weight; weak guide: 7 and 10 vs 31 and 28).
- Complement only (distance to the negation, sign flipped): hurts at small weights (11 of 120 at .2), 80 of 120 at weight 1, 57/51 on the weak guide. It is a mirror of the same signal.
- Ablate: no mix + bonus, no net (greedy), bonus without the progress rule: all listed above. Without the net, strong guide: 21 of 120, so the strong net is the part that matters there.

## Q6 Where the bonus misleads (an_fail.txt)
Strong guide, lin 0.1 vs no bonus (120 tasks): both solve 84, bonus loses 7, gains 14, neither 15. Unsolved tasks sit very close: best distance reached is 1 or 2 bits in 20 of 29 failures without bonus and 17 of 22 with it. The bonus cannot fix a near-miss: the last 1-2 bits need an exact piece that is not "close". Tasks lost to the bonus: best distance 2-3 (it spent nodes polishing values that were at distance 2). Weak guide: the distance gets stuck at 2, 4 and 8 for most failures (even numbers, a few bit-flips away; 28 and 33 of 98 failures sit at 2 and 4); examples of the same target start at 4 and drop to 2 with the bonus and still fail. At big weights the search follows distance into local pockets (weight 2: 48 of 120).

## Pass lines
- D1 (+10 of 60, interval above 0, both seeds, strong guide): FAIL (+4 / +2).
- D2 (not worse on easy and medium): PASS (240 = 240; medium +15).
- D3 (real beats shuffled by 5): PASS.
- D4 cost: reported, small (about 4-5% wall).
- D5 (training: last round +12 with interval above 0 AND higher asymptote): last round yes in both seeds; asymptote higher in s0, not in s1. FAIL as written (partly = fail). Early curve: clearly lifted.
- D6 (integer: +12 with bonus net AND one hard trick): +16 [+6,+26] yes, trick by the net arm no (the no-net heavy HAND does one). FAIL as written.

## Limits
One trained net family, 2 training seeds, strong guide from one seed of training. Strong-guide test halves are only 60 tasks (intervals about +-6). The two seeds use halves of the same 120 tasks, so they are different draws but not independent of each other. The weight 0.1 for training was picked on the sizes 13-14 tasks which are inside the training-loop test set (mild leak). Baseline s0 is the old ZERO3 F0 (older code path, identical search at weight 0); baseline s1 is a fresh run. Trick weights (HAND 1/2/5) were tried on the tricks themselves (no held-out set; only 8 tasks). Cube shape = distance on a random subset of table bits, still solved against the full table.

## What I would do (proposal, untested)
Keep a small fixed bonus (0.05-0.1, distance to the target or to its negation) in self-play and at test time: cheap, never hurts the easy band, helps the medium band and the early curve. Do not expect it to fix the hard sizes: the strong net already reaches distance 1-2. Next real wall: the last 1-2 bits, which need exact pieces (not closeness).

## Files
PASS_LINES.md, dsearch.py (engine), common.py, exp1.py (sweeps), exp2.py (easy/medium), analyze1.py, analyze_fail.py, train1.py (training loop), analyze_train.py, cmp_train.py, res_*.json, progress_D0.*.md, state_D0.*.pkl, logs. int/ = C engine copy with the bonus (zc.c patched: bhw, bnw, dtarget), exp_int.py, tricks_d.py, analyze_int.py, res_int_m0.json, logs.
