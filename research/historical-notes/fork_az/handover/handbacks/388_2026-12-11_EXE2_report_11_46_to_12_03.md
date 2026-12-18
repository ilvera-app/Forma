time: 2026-12-11T11:03:01.195Z
source: agent-a3ff4abe891403f18.jsonl
(helper output, saved verbatim; not owner text)

# EXE2 report (11:46 to 12:03)

The Write tool refused REPORT.md, so the full report is here. Work folder: C:\Users\ilver\Desktop\AI\fork_az\guided\exe2\
- I wrote PASS_LINES.md there before any run.
- New code: lab\execB2.py and lab\sumB2.py. The rest of lab\ is a copy of exe1's lab, unchanged; I did not edit exe1.
- CPU only, BelowNormal, at most 3 processes. None of mine are still running. Disk C has 96 GB free. Milestone lines are in fork_az/MASTER.md.

## 1. Answer in plain words
**Main PASS: FAIL.** The learned start order does NOT make effort fall round after round.
- Every archive arm drops once, from round 1 (empty archive) to round 2.
- After that, LEARN stays roughly flat at about 800 tries per task.
- P1 (3 falls in a row, and the last 2 rounds below round 1) passes in only 1 of 3 seeds. It needed 2 of 3.

**What does work: the learned order stops the decay.**
- With exe1's distance order (DIST), effort gets WORSE as the archive grows: about 880 tries at round 2, about 1200 at rounds 9-10.
- With the learned order (LEARN), it stays about 800, and LEARN solves about twice as many tasks.
- LEARN is better than DIST in 3 of 3 seeds, in both the 10-round and the 20-round runs.

**Grown moves: no gain at equal budget.**
- GROW ≈ LEARN: 2/3 seeds slightly better in 10 rounds, 0/3 in 20 rounds.
- The grown moves do find the world's hidden 2-step motifs: 3 of 5 in every seed by round 10.
- But each new move adds a branch at every search step, which cancels the gain.

**[POST-HOC] 20-round run:**
- LEARN slopes slightly down in all 3 seeds: -1, -6 and -10 tries per round.
- Mean tries in rounds 14-20 vs rounds 2-6: 734 vs 788, 835 vs 867, 667 vs 803.
- That drift is small compared with the ±150 round-to-round noise. It is not the pass line.

**C check:** 0 wrong in 535 programs in the main runs. 1 wrong in 960 in the 20-round run (section 5).

## 2. Setup (pre-registered, plus 2 pilot fixes)
- **Steps:** the same 15 list steps as exe1 B.
- **Strict gate for the archive:** 24 probes + 40 random lists + every list of length ≤ 4 over 0..3.
- **Rounds and tasks:** 10 rounds. Each round: 16 training + 4 held-out tasks.
- **Fixed depth:**
  - Every round has 8 depth-3 + 8 depth-4 training tasks, and 2 + 2 held-out.
  - The depth is real: no shorter chain gives the same probe outputs.
  - Every task has a new behaviour.
- **World structure:** each seed has 5 hidden 2-step motifs. A task chain is about half motifs, half single steps. The solver never sees them.
- **Arms:** same tasks, same budget, same step guide (exe1's learned next-step ranker, retrained each round).
  - **NOARCH:** starts from the input only.
  - **DISTW:** exactly exe1: whole archived chains, ordered by output distance.
  - **DIST:** exe1's distance order, but over all prefixes of archived chains.
  - **LEARN:** a logistic start ranker over the same prefixes.
    - Hindsight labels, after each round: for every solved task, an archived prefix is "good" if its probe outputs equal those of some prefix of the solution.
    - Up to 40 "bad" prefixes per task. Retrained every round on all labels so far.
  - **GROW:** LEARN, plus one new step per round. The new step is the most-reused length-2 fragment in the archive (it must not equal one step or no-op on the probes).
  - All archive arms try their top 7 starts, then the plain input.
- **Pilot fixes:** made after a 3-round seed-0 pilot and before the real runs; both are logged in PASS_LINES.md.
  1. With 300 checks and a cold guide, 0 of 20 tasks were solved in every arm. Fix: every arm's guide gets a warm start from cheap labels on 300 random "dream" chains, with no task information.
  2. Even then, 300 checks left everything at the cap. Fix: 1500 checks per task, for all arms.

## 3. Main run results (10 rounds, pre-registered)
**Mean tries per new task (3 seeds averaged; an unsolved task counts as 1500):**

| arm | r1 | r2 | r3 | r4 | r5 | r6 | r7 | r8 | r9 | r10 |
|---|---|---|---|---|---|---|---|---|---|---|
| NOARCH | 1179 | 1165 | 1145 | 1198 | 1220 | 1153 | 1221 | 1186 | 1211 | 1197 |
| DISTW (exe1) | 1179 | 1281 | 1329 | 1303 | 1294 | 1379 | 1403 | 1376 | 1422 | 1375 |
| DIST | 1179 | 883 | 1035 | 1002 | 928 | 1049 | 1120 | 1126 | 1202 | 1227 |
| **LEARN** | 1179 | 860 | 822 | 868 | 760 | 788 | 710 | 842 | 906 | 791 |
| GROW | 1179 | 813 | 830 | 766 | 718 | 794 | 668 | 795 | 948 | 782 |

**LEARN per seed (tries per task, rounds 1 to 10):**

| seed | r1 | r2 | r3 | r4 | r5 | r6 | r7 | r8 | r9 | r10 |
|---|---|---|---|---|---|---|---|---|---|---|
| s0 | 1205 | 791 | 683 | 812 | 754 | 902 | 718 | 801 | 706 | 717 |
| s1 | 1130 | 903 | 812 | 1026 | 789 | 808 | 926 | 805 | 1060 | 991 |
| s2 | 1201 | 886 | 972 | 767 | 737 | 653 | 485 | 920 | 953 | 666 |

**Solved over 10 rounds (values are seed 0 / 1 / 2):**

| arm | solved (of 200) | held-out solved (of 40) | depth-4 solved (of 100) | reuse (solved from an archived start) |
|---|---|---|---|---|
| NOARCH | 71 / 71 / 66 | 15 / 13 / 13 | 0 / 0 / 0 | 0 |
| DISTW | 43 / 18 / 21 | 11 / 5 / 4 | 22 / 9 / 12 | 36/43, 10/18, 14/21 |
| DIST | 74 / 71 / 59 | 19 / 15 / 13 | 33 / 28 / 17 | 67/74, 63/71, 52/59 |
| LEARN | 109 / 92 / 112 | 25 / 17 / 19 | 54 / 36 / 41 | 102/109, 84/92, 105/112 |
| GROW | 117 / 90 / 113 | 27 / 16 / 20 | 61 / 35 / 45 | 110/117, 82/90, 106/113 |

**Pass lines**

| line | LEARN | GROW |
|---|---|---|
| P1: 3 falls in a row, and rounds 9 and 10 below round 1, in ≥ 2/3 seeds | **FAIL** (1/3, seed 2) | **FAIL** (0/3) |
| P2: solved in rounds 8-10 ≥ solved in rounds 1-3, in ≥ 2/3 seeds | PASS (2/3) | PASS (2/3) |
| P3: 0 wrong in C | PASS (535 programs, all arms) | PASS |
| **PASS** | **FAIL** | **FAIL** |
| E1: rounds 8-10 at least 15% below rounds 2-4 | 0/3 | 0/3 |
| E2: LEARN below DIST in rounds 6-10 | **3/3** (769 / 918 / 735 vs 1137 / 1133 / 1165) | |
| E3: GROW below LEARN in rounds 6-10 | | 2/3, tiny (708 vs 769, 953 vs 918, 730 vs 735) |
| E4: P1 on a 2-round moving average | 2/3 | 1/3 |

- DIST also passed P1 in 1 of 3 seeds. Every archive arm drops from round 1, so P1 alone says little. That is why E1 was written down before the run.

## 4. [POST-HOC] 20-round run
- Arms: DIST, LEARN, GROW. Same seeds; the first 10 rounds are identical to the main run.

| arm | seed | mean tries r2-6 | mean tries r7-13 | mean tries r14-20 | slope r2-20 (tries per round) |
|---|---|---|---|---|---|
| DIST | 0 / 1 / 2 | 936 / 941 / 1062 | 1129 / 1161 / 1174 | 1182 / 993 / 1069 | +18.0 / +1.2 / -0.8 |
| LEARN | 0 / 1 / 2 | 788 / 867 / 803 | 798 / 867 / 753 | 734 / 835 / 667 | -1.3 / -6.1 / -9.5 |
| GROW | 0 / 1 / 2 | 732 / 852 / 768 | 772 / 911 / 746 | 780 / 845 / 677 | +8.0 / -3.3 / -6.9 |

- LEARN, 20 rounds:
  - P1: 1/3. E1 (rounds 18-20 vs 2-4): 2/3. P2: 3/3.
  - LEARN vs DIST over rounds 6-20: better in 3/3 seeds (775 / 848 / 706 vs 1161 / 1073 / 1107).
- GROW vs LEARN over rounds 6-20: 0/3.

## 5. Wrong program (20-round run only)
- Where: seed 1, GROW arm, round 19.
- What: the gate accepted `keeplt keeplt drop1 first3` for the real task `keeplt keeplt drop1`.
- Why the gate missed it: on every list of length ≤ 4, two keeplt steps leave at most 2 items, so `first3` changes nothing. The 40 random lists also missed the bad case.
- C found 1032 wrong inputs out of about 3,000, all long lists.
- It was never used as a start, because only 1 round was left.
- Lesson (same as exe1): the gate also needs some long inputs.

## 6. Cheat audit
- Held-out tasks were tested at round start, against the archive, the ranker and the grown moves as they were then. Only after that did they enter the archive and the labels.
- Counted in every arm and seed:
  - 0 held-out tasks in the archive before their test;
  - 0 archived programs with a held-out task's behaviour.
- Ranker labels and grown moves come only from archived solutions. The hidden generator chains are used only to build tasks and for the C check.
- The start ranker sees the target outputs (the spec) and the archived prefixes, never the generator chain. Its "pop" feature (how often this start was good before) comes from past labels only.
- Not counted as tries: the cheap labels, the ranker scoring and the dream warm start. This matches exe1, and it is the same for every arm.
- The hidden motifs are a design choice that favours archives and grown moves. Grown moves still gave no gain.
- Post-hoc items:
  1. The 2 pilot fixes. They came after a pilot with no solves, before the real runs.
  2. The 20-round run.
  3. The slope numbers.
- I looked at examples (LEARN, seed 2, rounds 6-7) and they are real reuse. For example, task `dedup evens at1` was solved in 51 tries from the archived prefix `evens dedup`. Found chains are often equal-behaviour reorderings of the hidden chain, and C confirms them.

## 7. Verdict
- **Compounding at fixed depth: FAIL.**
  - The archive gives a one-time drop, from 1179 to about 800 tries.
  - It also makes depth-4 tasks solvable at all: NOARCH solved 0 of 300.
  - After that, effort per task stays nearly flat, with at most a slight drift down over 20 rounds.
- **Learned start order vs distance order: clear win, 3/3 seeds.** The distance order gets worse as the archive grows: more look-alike starts push the useful ones out of the top 7. The learned order does not get worse. This fixes the decay seen in exe1, but it does not turn into a steady fall.
- **exe1's whole-chain archive (DISTW) is worse than no archive at fixed depth.** Prefixes are needed.
- **Grown moves: no gain at equal budget.**

## 8. Next steps [PROPOSAL]
1. Learn the step order from each start, or rank start-plus-step pairs together using the learned score. Right now only the start is learned, and the deepening below it uses a step guide that hardly changes. That is the likely reason for the flat part.
2. Grown moves should replace branches, not add them: at each search step, try only the top few steps plus the moves.
3. Add long random lists (length 10-60) to the gate.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\exe2\)
- PASS_LINES.md. REPORT.md was refused, so this hand-back is the report.
- Code in lab\: execB2.py (new), sumB2.py (new); the rest are copies of exe1's lab.
- lab\res\ (all result files):
  - main run: exB2_s{0,1,2}.json and .log, plus exB2_summary.json;
  - 20-round run [POST-HOC]: exB2_r20_s*.json and .log, plus exB2_r20_summary.json;
  - C checks: cB_exB2_*.json and .log;
  - exB2_pilot_s0.json is the pilot only and is not used in the results.
