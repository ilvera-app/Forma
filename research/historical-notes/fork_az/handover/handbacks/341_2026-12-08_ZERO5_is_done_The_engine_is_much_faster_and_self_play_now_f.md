time: 2026-12-08T23:58:08.950Z
source: agent-aec00585c3c778c82.jsonl
(helper output, saved verbatim; not owner text)

ZERO5 is done. The engine is much faster and self-play now finds bigger programs. But the test flattens at about 90-100 of 240, and the size-stretch source is not better than the zero4 source. 0 of 8 hard tricks fell. The full report with per-round tables is in C:\Users\ilver\Desktop\AI\fork_az\guided\zero5\REPORT.md. The pass lines are in PASS_LINES.md there, and I appended one line to fork_az/MASTER.md section 6.

**What was built** (all in zero5/; zero4, triad1 and the other protected folders untouched)
- **C engine** (zc.c, zc.py): same search rules as zs4.py. For the plain and HAND arms the whole inner loop runs in C; for the net arm the scoring runs in C too. Every solution is still re-checked by the independent scalar judge, and judge_bad is 0 in every run, round and baseline.
- **Speed**, nodes per second, python then C (speed_test.log):

| arm | before | after |
|---|---|---|
| plain | 158k | 3.4M |
| HAND | 63k | 4.0M |
| net | 20k | 356k |

  - That is 17-63x. At 4M nodes, plain and HAND run at 1.3-2.2M per second and the net at 0.26-0.29M per second.
  - Same net on the same task: Python and C both produce 58,697 unique nodes.
- **Memory limit**: about half of all nodes are new stored values. At the 2.5 GB cap the search stops after about 17-30M nodes, so 64M budgets were never reached.
- **Size-diverse source with ZPD sampler**: structures chain, wide, shared, random tree and motif mix; heavy-tailed sizes that track mean solved size plus an adaptive stretch k; a 2-try pilot; a budget ladder of 200k, 2M and 20M nodes; hindsight rows only on the solution path, weighted by size and rarity.
- **Runs**: main with 2 seeds for 12 rounds, and FIXE (zero4 source with the same engine, ladder and row design) with 1 seed for 14 rounds. Each ran 96 tasks per round. Test: 240 random expressions of sizes 5..24 at 300k nodes.

**Results** (solved of 240; test at 300k nodes)
- **Baselines**: plain 73, HAND 91, HAND+mix 91, zero4 nets 95 and 95, random net 57.
- **Round 12**: main seed 0 got 90, main seed 1 got 97, FIXE got 91, and FIXE reached 100 at round 14.
- **Controls**: frozen round-1 net 55, 55, 51; shuffled labels 51, 51, 57.
- **Self-play solution size** (ops in the found program):

| | zero4 | zero5 |
|---|---|---|
| mean | 2.5 | 4.5-5 |
| largest | 9 | 16-21 |

  - Mean found size rises 0.24-0.29 ops per round, with the interval above 0 in both seeds.
  - The 20M-node ladder level gives the biggest solutions.
- **Curve fits**: test count against round is saturating in every run (AICc 46-50, against 58-60 linear and 63-65 exponential). Exponential won 0 of 300 noisy refits.
- **Source comparison**: stretch source minus FIXE is -1 [-11,+8] for seed 0 and +6 [-4,+15] for seed 1. The stretch source is not better.
- **Against baselines**: main minus HAND+mix is -1 [-12,+10] and +6 [-5,+18]. Against the zero4 net it is -5 [-14,+4] and +2 [-8,+13].
- **Hard tricks**: 0 of 8 (parity, popc, rev, clp2, flp2, invgray, absdu, selnz) fell. Tested with both main nets at 4M and 16M and at the memory cap; HAND+mix at 4M, 16M and the cap; plain at 4M and 16M. The 64M requests were stopped by the memory cap at roughly 17-29M nodes.

**Pass lines**
- **PASS**: Z1 speed, Z5 retraining matters (+35 to +46 over frozen and shuffled), Z8 judge, Z9 no collapse.
- **FAIL**:
  - Z2: the mean found size line was 5.0 and I got 4.9 and 4.5. The largest-solution part passed (16 and 16).
  - Z3, Z4, Z7.
  - Z6a (F50 not up by 2) and Z6c (test count not still rising).
- Z6b (self-play size rises) passed.

**What stops it**
- The test plateaus at the HAND and zero4-net level, and more nodes alone do not crack the hard tricks.
- The memory cap is a real wall for the hard tricks.
- This is a guess I did not test: the search sets how big the solved programs are, not the task source. Larger tasks mostly collapse to small programs or are unsolvable.

**Caveats**
- Nominal sizes of random expressions collapse, so F50 on the test is a weak measure. I report counts of found programs with 4, 6, 8 or more ops beside it.
- Two earlier launches were aborted and are reported in PASS_LINES.md, with their logs in aborted_v1/ and aborted_v2/. The first had too few training rows. In the second, the stretch source stuck at 54 of 240 for 3 rounds while FIXE jumped to 83, because the size estimate used nominal sizes. The reported main runs are the third launch, with a faster controller and more small tasks.
- Main ran 12 of 14 rounds (stopped to run the tricks). FIXE has 1 seed. The tricks were tested only on the round-12 nets.

**Files** (all under C:\Users\ilver\Desktop\AI\fork_az\guided\zero5\)
- REPORT.md
- PASS_LINES.md
- final5.out and analyze5.out (numbers)
- progress_main0.md, progress_main1.md, progress_fixE0.md, progress_base.md and progress_tricks.md (round and trick lines)
- Code: zc.c, zc.py, z5.py, z5lib.py, z5tasks.py, tricks5.py, base5.py
