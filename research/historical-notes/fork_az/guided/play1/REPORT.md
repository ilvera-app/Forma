time: 2026-12-10T11:16:10.048Z
source: agent-a2982fa475de494f6.jsonl
(helper output, saved verbatim; not owner text)

PLAY1 FINAL REPORT (2026-12-10, 09:20 to 12:25). Write refused REPORT.md, so this is the full report. Please save it as fork_az/guided/play1/REPORT.md. I already added the MASTER.md section 6 line.

## Verdict
- Free play works. With no task given, it builds a big checked library: 105k behaviours, alternative programs per behaviour, and cheaper rewrites proven equal. A small model can also learn what a program's structure does.
- Using the library helps. The learned part-picker solves +11 more of 86 held-out tasks than plain search, and +8/+9 more than random picking.
- But it does not beat simple pickers that use no learning (nearest by Hamming distance, most-used parts).
- It does NOT compound: the solved count stays flat over rounds (44-49) and CPU per solved task rises. Not exponential.
- The wall is PICKING. When the true parts are handed in, 36-40 of 40 random tasks fall in about 160 nodes.
- L1 and L2 PASS. L3, L4, L5, L6 and L7 FAIL.

## What was built (fork_az/guided/play1/; nothing else changed)
- **World (lang.py):** integer programs over x and y that work at any width (4 to 32).
  - Given aid (domain knowledge): leaves x y 0 1 W M; ops not neg add sub mul and or xor shl shr ltu; 4 loop combinators (doubling shift right/left, fold over bits LSB-first / MSB-first) whose body is a binary op or an earlier find.
  - Fingerprint: 464 probe points at widths 4,5,6,8,12,16,32.
  - Proof set: all pairs at widths 4,5,6,8 plus 7,000 random points at widths 12,16,32.
  - An independent scalar judge (plain Python ints).
- **Free play (play.py, enumer.py):** vectorised bottom-up search, about 80k programs per second.
  - Each round mixes 12 earlier finds (as leaves) and 6 earlier functions (as calls and loop bodies) with the given ops.
  - Keeps up to 15k NEW behaviours per round: rare coarse classes first, cheap basics always.
  - Records alternative programs and proven-cheaper rewrites.
  - Held-out fingerprints are forbidden, so play never stores a test behaviour.
- **Learn (model.py):** two-tower net trained on play pairs (behaviour, sub-behaviour or function used inside one of its programs): 20k pairs in round 0, up to 119k later. props.py: program structure -> 6 properties.
- **Use (run.py):** 86 held-out tasks.
  - 45 named: pc/tasks.py tricks with at most 2 inputs, plus smear, ctz, clz, bitlen, pow, isqrt, prefxorl, popdiff, hamm, revxor, lowmask.
  - 41 random deep compositions (7-12 ops).
  - Budget: 200k nodes per task.
  - Guided arms = one shared cached plain search per task (plaincache/) + meet-in-the-middle joins: T = xor/add/sub(part, r), T = u(part), T = op(part, part). All lookups are charged as nodes.
- **Controls:** PLAIN; RANDOM; KNN (nearest by Hamming distance, no learning); FREQ (most-used parts = pure play without learning); SHUF (model trained on shuffled labels); NONOV loop (random compositions of random parts, no novelty selection).

## Main table (K = 3000 shortlisted parts; last round of each run; solved of 86)
| run | rounds | PLAIN | LEARNED | KNN | FREQ | RANDOM | SHUF |
|---|---|---|---|---|---|---|---|
| MAIN seed 0 | 0-6 | 33 | 44 | 45 | 43 | 36 | 36 |
| MAIN seed 1 | 0-4 | 33 | 44 | 45 | 44 | 35 | 37 |
| NONOV seed 0 | 0-7 | 33 | 49 | - | - | 37 | - |
| NONOV seed 1 | 0-7 | 33 | 45 | - | - | 37 | - |

LEARNED by round:
| run | solved per round | slope per round [95%] |
|---|---|---|
| MAIN s0 | 45 45 45 46 43 42 44 | -0.39 [-0.76, -0.03] |
| MAIN s1 | 45 45 45 45 44 | -0.20 [-0.36, -0.04] |
| NONOV s0 | 44 45 47 45 49 48 48 49 | +0.68 [0.38, 0.98] (log fit best) |
| NONOV s1 | 45 47 48 45 45 46 46 45 | -0.13 [-0.42, 0.17] |

Paired tests, last round (LEARNED minus X, 95% bootstrap):
| run | vs PLAIN | vs RANDOM | vs SHUF | vs FREQ | vs KNN |
|---|---|---|---|---|---|
| MAIN s0 | +11 [6,17] | +8 [3,14] | +8 [2,14] | +1 [-3,5] | -1 [-5,3] |
| MAIN s1 | +11 [5,17] | +9 [4,15] | +7 [3,12] | 0 [-5,5] | -1 [-5,3] |
| NONOV s0 | +16 [9,24] | +12 [6,19] | - | - | - |
| NONOV s1 | +12 [6,19] | +8 [3,14] | - | - | - |

- MAIN minus NONOV: -5 [-10,-1] (seed 0) and -1 [-7,4] (seed 1). Novelty selection did NOT help.
- Cumulative CPU per solved task: MAIN s0 rises from 10 s to 106 s; NONOV s0 from 6 s to 44 s.
- Exponential fit never wins.

First version (K = 24 parts; out_MAIN_s0 rounds 0-1, out_NONOV_s0 8 rounds):
- LEARNED 36 vs PLAIN 33. NONOV flat at 33-37.
- Parts as extra search LEAVES (LEAF arm) was WORSE than plain: 27 and 23. Extra leaves multiply branching, the same as SOL2's macros.
- That failure is why the join version was built.

## Diagnosis: why flat (diag.py, diag2.py, diag3.py; 40 random tasks whose true program is known)
| test | result |
|---|---|
| true sub-behaviours HANDED IN as parts (oracle) | join solves 36/40, leaves 40/40, median about 160 nodes (plain fails them at 200k) |
| are the true root parts in the play archive (NONOV, 120k)? | 34 of 67 (51%). By round: 17,31,32,32,32,32,33,34 (rises in round 1, then flat) |
| rank of the true parts present (of 120k) | learned median 6,786, top-24: 1 of 34. KNN median 16,069, top-24: 4 |
| shortlist size K (NONOV archive) | LEARNED K=24/300/3000/30000/all: 34/42/48/46/33. KNN 42/44/47/45/33. SHUF 33/33/35/45/33. RANDOM 33/34/36/42/33. Ceiling if lookups were free: 50 |
| ARCHIVE-JOIN (no learning: every plain node looked up in the whole archive, cost 5 nodes per plain node) | 46 of 86 with the round-0 archive, 47 with 90k-120k behaviours (MAIN and NONOV): flat |

Plain reading:
1. The join step itself works.
2. Half of the needed parts exist in the library.
3. The learned picker is about 10x better than random, but far too coarse to put the right part in a short list, and no better than nearest-by-Hamming.
4. Almost all useful parts are cheap ones found in round 0. Later rounds add rare, odd behaviours (novelty) that held-out tasks do not need. So more library does not mean more solves, and growth stays flat.

## Pass lines (PASS_LINES.md written before results; an addendum fixed K=3000 before the K=3000 runs)
| line | result | verdict |
|---|---|---|
| L1 landscape | MAIN s0: 105k behaviours. 1,730 behaviours have 2 or more programs (mean 3.68 programs each). 444 cheaper rewrites proven. 2,001 alternatives proof-checked, 0 wrong. Audit of 600 behaviours: 0 fingerprint mismatches. Scalar judge: 24,000 checks, 0 wrong. CAVEAT: 178 probe-equal candidates failed the proof set (8%, caught and not stored). 2,281 stored alternatives are only probe-checked, so they may hold about 8% wrong. Only 1.6% of behaviours have 2 or more programs. | PASS as written |
| L2 forward model (structure -> property, tested on next-round behaviours) | balanced accuracy vs 0.50: depends-on-y 0.996, monotone 0.972, bitwise-local 0.993, low-to-high 0.690, high-to-low 0.649, injective 0.629 | PASS, 6/6. The first three are close to readable from the tokens. |
| L3 guide beats all controls | beats PLAIN (+11) and RANDOM (+8/+9); SHUF control is clean. Does not beat FREQ (+1/0) or KNN (-1/-1). | FAIL |
| L4 fewer nodes | median ratio 1.00 on tasks plain solves (equal by construction: the arms contain plain) | FAIL |
| L5 compounding | MAIN slopes negative; MAIN minus NONOV -5 / -1 | FAIL |
| L6 faster than linear | exponential never chosen; CPU per solve rises | FAIL |
| L7 aid falls | self-found share of solution nodes 0.13 -> 0.11 | FAIL |

- Leak check: 0 test fingerprints in any of the 5 archives.
- Judge-bad solutions: 0 in every arm and every round.

## Examples (MAIN last round, not solved by PLAIN; A = a part found in play; all verified on the proof set and by the scalar judge)
- clp2 = A580 + 1, with A580 = dr.or(x + M), i.e. smear(x-1).
- flp2 = A587 xor dr.or(x), with A587 = dr.or(x>>1).
- avgf = A8383 + (x and y), with A8383 = (x xor y)>>1.
- avgc = (x or y) - A8383.
- absdu (NONOV and ARCHIVE-JOIN) = neg(ltu y x) xor A115586.
- Also found: times7, minu/maxu (NONOV union over rounds), abs (NONOV s1 union).
- Never solved by any arm: rev, pow, isqrt, signed min/max, cmp, sdiv2, addovf, clearrun.

## What is by construction
- PLAIN is the same every round.
- Guided arms contain plain, so they cannot lose on tasks plain solves (this is why L4 = 1.00).
- Test families are forbidden in play, so play cannot look them up.
- The loop combinators are given, so parity, popc, ctz, clz, bitlen and smear are easy for every arm.

## Deviations and resources
- Max 2 of my own processes at a time, BelowNormal, plus one 10 s test process.
- Three crashes on machine-wide memory spikes caused by other helpers:
  - NONOV K3000 s0 rerun from scratch (crashed log kept: nonov_K3000_crashed_log.txt).
  - MAIN s0 round 7 lost (rounds 0-6 kept).
  - MAIN s1 round 5 lost (rounds 0-4 kept).
  - A MemoryError retry was added around training and solving (not around play).
- K=3000 was chosen on the NONOV s0 archive after seeing the K=24 results. This is declared in the PASS_LINES addendum; MAIN s0, MAIN s1 and NONOV s1 are the test.
- NONOV random compositions do not use function calls (MAIN does).
- The list world was not built.
- An earlier handback was forced early; the coordinator asked me to continue.

## Proposal (untested)
The lever is picking with the target and the candidate seen TOGETHER ("is T minus part simple?"). Exact lookup already does this for one join step (ARCHIVE-JOIN 46-47).

Next untested ideas:
1. Two-step joins (part, part, plain).
2. Play that keeps cheap, reusable pieces like those held-out-like targets need, instead of rare odd ones.

## Files (fork_az/guided/play1/)
PASS_LINES.md, progress.md, lang.py, enumer.py, play.py, model.py, tasks.py, run.py, props.py, diag.py, diag2.py, diag3.py, audit.py, analyze.py, analyze_K3000.txt, analyze_K24.txt, props_MAIN.txt, audit_MAIN.txt, diag_nonov.out, diag2_nonov.out, diag3_nonov.out, diag3_main.out, out_MAIN_s0_K3000/, out_MAIN_s1_K3000/, out_NONOV_s0_K3000/, out_NONOV_s1_K3000/, out_MAIN_s0/, out_NONOV_s0/ (K=24 v1), plaincache/.

Nothing of mine is still running.
