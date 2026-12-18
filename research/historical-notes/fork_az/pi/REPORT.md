# PI report: planter vs finder (arena B), 2026-12-07

## Short answer
- **FAIL.** The early kill line was hit. The finder does not learn anything useful from self-play.
- The finder did find about 20% more real bugs than the E6 breaker within 8 queries (22.5% vs 18.7%, relative +20.1%, CI +8.8% to +35.8%). But a finder that does NOT learn (one query from each strategy in turn, picked at random) gets the same gain (22.4%, +19.4% over E6). A finder trained on shuffled data gets it too (22.4%). So the gain comes from mixing strategies, not from self-play. Pass lines P2 and K (see PASS_LINES.md, written before) FAIL. I do not count the +20.1% as a pass.

## Setup (what was built, all in fork_az/pi/)
- Held-out = real bug pairs of test repos (repo split by md5 mod 2): 470 pairs, 90 repos. The finder and planter never saw them. Ceiling: only 186 of 470 (39.6%) can be separated by ANY input in the E6 stream (confirmed on fresh copies).
- Finder = plan that spends Q queries over 14 input strategies (the E6 generator tags: plit, fn, obj, objp, objr, objall, objmiss, sm, arr, num, base, lit, rnd, prod). Inside a strategy it draws at random. Success chance is computed exactly (draw without replacement), not sampled. A plan is learned per type-bucket by greedy coverage on planted bugs.
- Planter = 10 mutation kinds (flip comparison, flip and/or, change + - * /, off by one, change constant, drop guard, swap branches, negate condition, drop an and/or operand, remove case). Its kind prior comes from the TRAIN-repo real fixes (fix to parent edit, token diff). Each round it re-weights kinds by how well they survive the finder.
- Planted bugs: 3,496 mutants of TRAIN-repo functions (random part of a 7,904 pool; I stopped at 3,496 because the PC was busy). 129 did not load, 1,890 showed no difference anywhere (void), **1,477 valid**. Same sandbox as E6 (node --permission, no writes, no child process, empty env, network blocked, Idle priority, 2 processes).
- Real held-out pairs: both versions run on the same inputs; difference counts only if confirmed on fresh copies.

## Numbers (held-out real, success within Q queries, paired, 95% CI over repos)
| | Q=8 | Q=32 |
|---|---|---|
| E6 breaker (native order, no learning) | 18.7% | 24.0% |
| random boundary (edge dictionary only) | 19.4% | 23.0% |
| round 0 finder (round-robin over strategies, NO learning) | 22.4% | 28.7% |
| finder after 4 self-play rounds | 22.5% | 29.2% |
| control A (learned plan, strategy names shuffled, mean of 30) | 21.3% | 27.7% |
| control B (plan learned from shuffled data) | 22.4% | 29.5% |
- Finder vs E6: Q=8 +3.8 pts [+1.7, +5.9], relative +20.1% [+8.8, +35.8]. Q=32 +5.1 pts, relative +21.4% [+12.0, +33.2].
- Finder vs round 0 (no learning): +0.1 pts [-0.8, +1.1] at Q=8; +0.4 pts [-0.4, +1.3] at Q=32. Nothing.
- Round-0 (no learning) vs E6: +19.4% [+8.0, +33.9] at Q=8. Same gain.
- Finder vs control B: +0.1 pts. vs control A: +1.2 pts [+0.2, +2.2], tiny, and control A's labels are shuffled only to show the plan carries little; it is not a clean "flat" control since it is itself +14% over E6.
- Per round (real, Q=8): round 1 21.5, round 2 21.3, round 3 21.3, round 4 21.3 (E6 18.7; round 0 22.4). **Kill rule: round 2 not above round 0 -> kill.** Rounds 3 and 4 do not change (planter weights barely move, the plan stops changing). On held-out planted bugs the finder (53.9%) is even below plain round-robin (58.4%).
- Random boundary is NOT better than E6 (+3.5% [-8.4, +17.3]). So the gain over E6 is from using several strategies with random order instead of E6's fixed order, not from learning.

## Planter side
- Of 3,496 plants: 42% valid, 54% void (no input shows a difference in the E6 stream; equivalent or in unreachable code), 4% did not load. Valid share by kind: negate condition 57%, swap branch 49%, flip comparison 47%, remove case 19% (lowest).
- Real fixes (train repos, 542): only 15% are a small single edit of a kind the planter has (const 31, drop guard 30, and/or operand 17, case 2, comparison 2). The rest are bigger rewrites: 234 big, 122 other, 82 multi, 22 empty diff. So planted bugs are NOT like most real bugs.
- Of 1,477 valid plants: 63% have a kind that is >= 2% of real fixes; only **8.9%** have the exact same abstract token edit as some real fix. Weak match.

## Hand check (hand.txt): 20 of 101 pairs with finder chance >= 50%, random
- 20 of 20 are real behaviour differences between fix and parent (different output or a thrown error on one side). Not noise.
- 6 of 20 are "one side throws TypeError, the other returns a value" on a guessed input (negotiator, dot-prop, ansi-colors, fast-equals, pretty-ms, domutils). Real, but may just mean one version checks types differently, not a wrong answer.
- Label noise I saw: humanize-duration (3 pairs: the "fix" is a different language function), semver (rewrite), vfile-location (rename). They are separations of two different functions, not clean bug fixes.

## Honest limits
- Self-play data is 3,496 plants, a random half of the pool; the learning signal might need more, but round-robin already equals the learned plan, so I do not expect a large change. Not tested.
- Baseline E6 here = native order of the E6 search stream only (no generic probes, no mutation growth: that part starts after Q=32 anyway).
- Strategy pool is the same E6 generator; a finder with new strategies (not tags) could differ. That would be a new test.
- Held-out set has 470 pairs; CI is wide (about +-14 relative points).

## Files and safety
fork_az/pi/: PASS_LINES.md, harness_pi.js, run_pi.py, mutate.js, mk_mutants.py, difftok.py, selfplay.py, run_selfplay.py, selfplay_out.txt (full output), real_test.jsonl, mut_out.jsonl, mut_pool.jsonl, hand.txt. 200 MB. All my processes stopped. Nothing changed in e2e/, pv4/, night*/, Lean, Ilvera OS. No downloads. Disk C ~110 GB free.
