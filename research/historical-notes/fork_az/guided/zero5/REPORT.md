# ZERO5 REPORT (2026-12-08/09). Integer world. Short, plain words. Pass lines: PASS_LINES.md (written before the learned numbers; two restart notes are at the end of it).

## One line
The new engine is 17-63x faster and the self-play now finds much bigger programs (mean 4.5-5 ops, largest 16-21; zero4: mean 2.5, largest 9). But the test count still flattens at about 90-100 of 240, the same as the hand rule and the zero4 net (91 / 95). The size-stretch source is NOT better than the plain zero4 source. 0 of 8 hard tricks fall, even at the memory limit (about 20-30M nodes). So: it keeps going a little (bigger self-play solutions), it does not keep going where it counts (the test), and what stops it is below.

## What was built (fork_az/guided/zero5/; zero4 untouched)
- C engine (zc.c, zc.py): same search rules as zs4.py (best-first, behaviour dedupe, mixed expansion), hand and net scoring in C. Same programs checked by the independent scalar judge.
- Speed (speed_test.log), nodes per second, python -> C: plain 158k -> 3.4M (U8) / 84k -> 2.3M (B4); HAND 63k -> 4.0M / 35k -> 1.2M; net 20k -> 356k / 13k -> 320k. That is 17x to 63x. At 4M nodes: plain/HAND 1.3-2.2M per second, net 0.26-0.29M per second (net scoring is the cost). Budgets 4M-16M are normal now; 64M stops at a memory cap (2.5 GB) after 20-30M nodes because half of all nodes are new values that must be stored.
- Task source (z5tasks.py): structures chain, wide tree, shared subterms, random tree, motif mix (ladder, mask-and-shift, swap, compare-select, smear). Heavy-tailed size (lognormal), location = mean nominal size of solved tasks + stretch k, k adapts to the pilot solve rate, floor of small tasks. Pilot: 2 noisy tries at 20k nodes. Budget ladder 200k -> 2M -> 20M nodes (at most 3 tasks at 20M per round). Collapsed (trivial) tasks removed. Exact tricks excluded.
- Rows (z5lib.py): solution path + hindsight sub-targets ONLY on the final solution path, weights by size and rarity (x1 / x3 / x8 for the ladder level), easy tasks (<= 2 ops) weight 0.4.
- Runs: main (stretch source) seeds 0 and 1, 12 rounds; FIXE = zero4 source (random trees 5..14, same engine, ladder, rows), 1 seed, 14 rounds. 96 tasks per round. Test: 240 random expressions, size 5..24 (12 per size), 300,000 nodes per task for every arm. Judge bad: 0 in every run, every round, every baseline.
- Aborted first launches (in aborted_v1/ and aborted_v2/, told in PASS_LINES): data starvation (v1), the stretch source stuck at 54/240 for 3 rounds (v2; size location came from nominal sizes that collapse, tasks too hard, controller too slow). The reported main runs are the third launch, with a faster controller and more small tasks.

## Baselines on the 240 test tasks (300k nodes)
plain 73, HAND 91, HAND+mix 91, zero4 net seed0 95, zero4 net seed1 95, random net 57. Found programs with >= 6 ops: plain 0, HAND 2-4, zero4 nets 16-17.

## Per-round table (learned net, solved of 240 on the test; "found>=6" = solved tasks whose program has >= 6 ops)
| round | main s0 | main s1 | FIXE | main s0 found>=6 | main s1 | FIXE |
|---|---|---|---|---|---|---|
| 1 | 55 | 55 | 51 | 0 | 0 | 0 |
| 2 | 55 | 53 | 55 | 0 | 0 | 0 |
| 3 | 65 | 73 | 83 | 5 | 4 | 9 |
| 4 | 86 | 83 | 84 | 12 | 5 | 10 |
| 5 | 86 | 95 | 90 | 9 | 11 | 10 |
| 6 | 96 | 95 | 92 | 22 | 13 | 14 |
| 7 | 100 | 92 | 98 | 23 | 13 | 20 |
| 8 | 96 | 99 | 95 | 24 | 23 | 20 |
| 9 | 98 | 102 | 91 | 27 | 26 | 23 |
| 10 | 96 | 101 | 93 | 26 | 21 | 23 |
| 11 | 97 | 98 | 97 | 30 | 24 | 25 |
| 12 | 90 | 97 | 91 | 20 | 22 | 19 |
| 13-14 | not run | not run | 98, 100 | | | 28, 24 |

Self-play per round (found program size in ops; main s0 / main s1 / FIXE):
- mean: 2.1,2.0,2.4,3.2,3.8,3.8,4.0,4.4,4.6,5.1,4.6,4.9 / 2.1,1.9,2.2,3.3,3.4,4.0,4.0,3.8,3.8,4.5,4.4,4.5 / 2.2,2.0,2.4,3.6,4.0,3.5,3.8,4.4,5.0,5.7,4.0,5.4,5.1,4.5
- largest: 5,4,8,7,8,10,10,12,11,17,14,16 / 4,5,5,10,9,10,10,10,10,15,17,16 / 4,4,7,10,11,10,10,12,17,21,16,19,21,16
- solved of 96: 62,46,47,57,74,62,72,72,69,69,63,58 / 56,43,49,51,63,70,62,69,57,67,74,70 / 49,48,41,39,58,57,62,57,66,57,56,56,58,55
- the budget ladder pays: found size by level, main s0: level 1 mean 3.5, level 2 mean 5.2; tasks solved only at 20M nodes (level 3) had found sizes 3-12 (main) and 4-17 (FIXE).
- Controls (round 12): frozen round-1 net 55 / 55 / 51; shuffled labels 51 / 51 / 57.

## Pass lines
- Z1 engine speed: PASS (17-63x, 0 judge mismatches; python and C give the same node counts on test runs: 58,697 = 58,697 unique nodes with the same net).
- Z2 bigger solutions: FAIL on the mean (last 3 rounds 4.9 and 4.5, line 5.0); largest >= 12 in both seeds: PASS (16 and 16). Against zero4 (mean 2.5, largest 9) it is about 2x, but the written line says 5.0.
- Z3 beats the baselines at 1.25x: FAIL. Round 12: 90 and 97 vs best baseline 95 (line 119). Paired difference vs HAND+mix: -1 [-12,+10] and +6 [-5,+18]; vs zero4 net: -5 [-14,+4] and +2 [-8,+13]; vs plain: +17 [+6,+29], +24 [+13,+35].
- Z4 source matters (>= FIXE + 12): FAIL. main s0 - FIXE = -1 [-11,+8], main s1 - FIXE = +6 [-4,+15] (FIXE round 12 = 91). The stretch source is not better. FIXE has 1 seed.
- Z5 retraining matters: PASS. Round 12: main minus frozen +35 [24,47] / +42 [31,54]; minus shuffled +39 / +46.
- Z6 keeps going: (a) F50 at round 12 >= round 4 + 2: FAIL (main s0 7 -> 0, main s1 8 -> 6; the F50 measure is noisy: window 36 tasks). (b) self-play found size rises: PASS in both seeds, OLS slope 0.29 [0.21,0.37] and 0.24 [0.15,0.30] ops per round (FIXE 0.24 [0.15,0.34]). (c) test count still rising over last 4 rounds: FAIL (slopes -2.3 and -1.8). Curve fits of test count vs round (AICc): saturating wins in all runs (main s0 50 vs linear 60, exponential 65; main s1 46 / 58 / 63; FIXE 49 / 68 / 72); in 300 noisy refits exponential never wins (0 of 300). NOT exponential.
- Z7 hard tricks: FAIL, 0 of 8 (parity popc rev clp2 flp2 invgray absdu selnz). Learned nets (main s0 and s1, round 12) at 4M, 16M (and 64M requested; it stops at the memory cap, 17-23M nodes); HAND+mix at 4M, 16M, 64M-request (stops at 20-29M); plain at 4M, 16M. 0 found anywhere. (progress_tricks.md has every line.)
- Z8 judge: PASS, 0 bad everywhere.
- Z9 no collapse: PASS. Self-play solved 43/96 or more every round; largest test drop after round 3 is 7 (main s0 round 12: 97 -> 90).

## What stops it (found; the first two are measured, the third is a guess)
1. The test count is bounded by what plain-like search can reach plus what the net adds on top of the hand distance. All three runs plateau at 90-100, the same level as HAND and the zero4 net, even with a 20M-node ladder in training and a 3x larger test budget (300k nodes). More nodes alone do not move the 8 hard tricks: even 20-30M nodes of plain, HAND+mix or the net (memory limit) find none of them.
2. The nodes are stored values, and half of every million is a new value. At about 10M stored values (2.5 GB) the search stops. The tricks need either more memory or a smarter search (not "more of the same").
3. (Guess, not tested) The size level of what gets solved is set by the search, not by the task source: tasks drawn at larger sizes mostly collapse to small programs or are unsolvable, so the source cannot make solved programs larger by itself. The 20M-node ladder level made the biggest solutions (up to 21 ops) but only for a few tasks per round, and those rows are a tiny part of the pool.

## Limits
- Nominal sizes of random expressions collapse (solved tasks with nominal size 20 have solutions of 2-3 ops), so "largest size solved" on the test is mostly not a hard-task measure. I report found-program-size counts (>= 4/6/8/10 ops) beside it. The pass-line F50 stays as written and is noisy.
- The stretch source used nominal size to set the location (flaw seen in aborted_v2, partly fixed by faster control). A better size signal (true size) was not built.
- FIXE: 1 seed. Main: 2 seeds, 12 rounds (runs stopped after round 12 to run the tricks; round 13-14 of main not run). Tricks tested only at round 12 nets. 64M-node budgets were never reached (memory cap).
- Equal total compute: main and FIXE used about the same nodes per round (80-200M, listed in state files, sp_hist).
- Not tried: library of solved pieces as new leaves, bigger memory (store only good nodes), true-size aware tasks.

## Files
zc.c zc.py (engine), z5lib.py (rows, trainer, test), z5tasks.py (source, sampler), z5.py (loop), base5.py, tricks5.py, final5.py/final5.out, analyze5.py/analyze5.out, speed_test.log, progress_main0.md progress_main1.md progress_fixE0.md progress_base.md progress_tricks.md, state_*.pkl, st_main*_r12.pkl, test5.pkl, aborted_v1/ aborted_v2/. Resume: `python z5.py main 0 12` (env NT=96 N3=3).
