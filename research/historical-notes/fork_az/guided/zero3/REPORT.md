# ZERO3 REPORT (2026-12-08). Short, plain words. Pass lines: PASS_LINES.md (written before any zero3 number).

## One line
Mixed expansion (half size order, half net order) is a big, real win in the exact boolean world: 24 rounds, the hard-task count reaches 306/360 and the frontier reaches the TOP of the test (size 14) by round 9. My new adaptive task source with hindsight relabelling did NOT help: it made things WORSE. String world: guide did not beat plain/hand (4 rounds). Integer world W2: NOT RUN.

## What ran (all numbers: 60,000 nodes per task, test = 60 functions per exact min size 5..14, HARD = sizes 9..14 = 360 tasks, judge_bad 0 in every arm of every round)
Test ceiling stays size 14 (a size-15 ladder does not fit in 6 GB). Same engine as zero2 (code copied to zero3/; zero2 untouched). One change vs zero2: size input clipped at 40 (hindsight values have huge tree sizes). aborted_v1/ = first launch of A, stopped after round 4-5 because tree sizes blew up the library (fixed, restarted).
Controls at 60k (same test): plain 10, HAND 106, HAND+mix 100, random net 3 (hard of 360); frontier 6 / 10 / 9 / 6.
Arms: F = fixed zero2 source, mixed expansion, 24 rounds (1 seed). A = adaptive source (compose solved pieces) + hindsight (2 seeds, stopped at round 9 and 7). B = A with "extend ONE solved piece by a small random piece" (stopped round 7). E = B's source WITHOUT hindsight (stopped round 15). Only ONE seed for F and E.

## Table: hard solved of 360, learned net, mixed expansion (policy-only expansion in brackets where run)
| round | F fixed (mix / no-mix) | A0 adaptive+hindsight | A1 | B0 | E0 extend, no hindsight |
|---|---|---|---|---|---|
| 1 | 30 (4) | 133 | 144 | 133 | 24 |
| 2 | 153 (15) | 146 | 144 | 168 | 74 |
| 4 | 174 (137) | 170 | 129 | 140 | 143 |
| 6 | 201 (187) | 160 | 174 | 164 | 153 |
| 8 | 256 (235) | 155 | - | - | 209 |
| 10 | 254 (270) | - | - | - | 249 |
| 12 | 276 (285) | - | - | - | - |
| 16 | 296 (311) | - | - | - | 281 |
| 20 | 303 (316) | | | | |
| 24 | 306 (322) | | | | |
Full per-round table: progress_F0.md, progress_A0.md, progress_A1.md, progress_B0.md, progress_E0.md; analysis: analyze3.py.
F frontier (largest level with >= 30/60): 7, 11, 11, 11, 11, 12, 13, 12, 14 (round 9) and 14 to the end. At round 24 per level 9..14: 59, 56, 54, 46, 44, 47 of 60 (zero2 at its round 16: level 13/14 = 35/27). Cumulative self-play nodes F: 185M. Mean DAG size of frontier tasks solved: ~14-19 flat after round 4 (the fixed source does not grow).

## Pass lines (as written)
- A1 (adaptive beats fixed by >= 24, lower bound > 0): FAIL, the opposite. A0 minus F: -101 [-121,-81] at round 8; B0 -69 [-89,-49] at round 7; E0 -47 [-67,-28] at round 8 and -18 [-35,-2] at round 15. A1 seed 1 also far below.
- A2 (not capped, both seeds frontier >= 13 and +12 from round 16 to 24): FAIL for A (stopped, flat at 150-170 and frontier 9-11). F (fixed source) is flat after round ~16 (296 -> 306); its frontier is capped by the test top (14), so growth cannot be measured. NOT shown.
- A3 (harder training tasks): FAIL. Mean frontier DAG size A 13-20 vs F 14-19; no 1.3x. Composed tasks mostly unsolvable (A: 99-143 of 240 unsolved after the big budget vs F: 3-5).
- A4 exponential: NOT supported. F hard-vs-round AICc: linear 177, exponential 180, saturating 137 (saturating wins). Compute per round ~7-8M nodes later (F) so no compute-exponential claim either.
- M1 (mixed expansion >= policy-only + 12 at rounds 8/16/24): PARTIAL as numbers: round 8 mix 256 vs 235 (+21); round 16 296 vs 311 (-15); round 24 306 vs 322 (-16). So FAIL at rounds 16/24: mixed is far faster EARLY (round 2: 153 vs 15; round 4: 174 vs 137) but the policy-only net catches up by round ~10 and is slightly better at the end. Stability: F mix had 1 drop > 15 after round 6, policy-only 0 (so no "stability dip" fix claim). Zero2 policy-only reached 205/240 hard at round 16; here mix reaches the equivalent in ~4 rounds.
- W2 integer: NOT RUN (0 of 10 bit tricks; nothing new vs zero2). Counts as not passed.
- W3 string/list: FAIL (see below), only 4 rounds.
- Ablations: in A0 round 8: learned 155, value-head 143, frozen (round-1 net) 133, shuffled 1. In E0 round 8: learned 209, value head 202, frozen 24, shuffled 2. So retraining beats frozen in E (+185) but not in A (+22, A stopped improving after round 1); shuffled labels = nothing in both. Policy-only vs value head: value head no better (as zero2). Oracle-trained: not repeated. Equal-compute plain (4x budget): NOT RUN.

## Why adaptive failed (found, partly tested)
Hindsight alone gave a strong ROUND 1 (133-144 vs 30 for F) but then the curve is flat. A0 frozen at round 8 = 133 = its round-1 level: later hindsight data added nothing. E (extension source, no hindsight) kept climbing but slower than F; so the source I wrote is worse than random expressions, not better. Likely reasons (guesses, untested): composed targets are random-looking functions, far above the frontier (A: 40-60% unsolved) or equal to what search already finds; hindsight values are on-policy easy values; both crowd out the useful "frontier" tasks in a capped 250k-row pool. I did not find a source that beats the fixed one.

## W3 string/list (str1 language, no lambdas, search values on 128 probe inputs, every solution re-checked on all 1,381 inputs, 0 probe-only false positives)
39 real behaviours (distinct, non-identity, expressible, strict removal: none of the 725 real behaviours is a training task) + 100 held-out landscape behaviours (min size 5-8). Budget 10,000 nodes, 4 rounds (progress_w3_s0.md, ~13 min each), hindsight on.
| arm | real rebuilt /39 | held-out landscape /100 |
|---|---|---|
| plain size order | 23 | 3 |
| HAND (size + 4*mismatch) | 21 | 19 |
| HAND + mix | 24 | 16 |
| random | 15 | 0 |
| learned mix R1 / R2 / R3 / R4 | 18 / 21 / 19 / 19 | 6 / 7 / 5 / 5 |
| learned policy-only R4 | 16 | 7 |
| frozen R4 / shuffled R4 | 18 / 18 | 6 / 1 |
Learned guide does NOT beat plain or HAND here (real: 19 vs 23/24; landscape: 5 vs 19). Memory-finding baseline: exact lookup in the 5,200-behaviour landscape store finds only 5 of the 39 real behaviours and 0 of 100 held-out; a full size-8 enumeration store (how these 39 were matched at all) finds all 39 by construction. So plain/HAND search BUILDS 21-24 of 39 from nothing at 10k nodes where the landscape memory finds 5: guided building does not write more than the unguided search does. Self-play found few tasks (14-17 of 120 solved small); data was mostly hindsight. Single seed, 4 rounds: weak evidence, but no sign of a gain.

## Not done / limits
2 seeds only for A (stopped early); 1 seed for F and E, so the F-vs-others comparison has seed risk (paired bootstrap is over tasks, not seeds). W2 not run, no equal-compute plain at 4x, oracle-trained not repeated, no size-15 test. W3 4 rounds, 1 seed, no lambdas. Resources: 3 python processes at BelowNormal, RAM < 1 GB each, nothing outside zero3/ changed; ladder14.bin kept (needed). Hindsight/composed targets were checked against the test functions (exact equality) before use. Every number is from my scripts; judge re-evaluation 0 bad.

## Files
PASS_LINES.md, z3.py (boolean driver, arms A/B/E/F), w3.py (string world), lang_s.py (copy of str1/lang.py), zs.py/zlib2.py (zero2 engine, size clip), analyze3.py, progress_*.md, state_*.pkl (190-220 MB each, can be deleted), controls_w1.pkl, aborted_v1/, z3_v1_A.py.
