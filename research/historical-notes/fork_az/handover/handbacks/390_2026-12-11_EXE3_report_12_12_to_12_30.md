time: 2026-12-11T11:27:06.336Z
source: agent-a1e06a48a0431b19f.jsonl
(helper output, saved verbatim; not owner text)

# EXE3 report (12:12 to 12:30)

The Write tool refused REPORT.md, so the full report is here.

- **Work folder:** C:\Users\ilver\Desktop\AI\fork_az\guided\exe3\
- I wrote PASS_LINES.md there before any run.
- **New code:** lab\execB3.py and lab\sumB3.py. The rest of lab\ is an unchanged copy of exe2's lab. I did not edit exe2.
- CPU only, BelowNormal priority, at most 3 processes. None of mine are still running. Milestone lines are in fork_az/MASTER.md.

## 1. Answer in plain words
**PASS: FAIL in all 3 new arms.**
- The 25% fall from rounds 2-4 to rounds 11-15 happened in only 1 of 3 seeds. It needed 2 of 3.
- The C check also found 1 wrong program (section 5), so the "0 wrong" line fails too.

**What did work: learning the step order makes every task much cheaper, in every round.**
- All 3 new arms used fewer tries than exe2 LEARN in rounds 6-15, in 3 of 3 seeds.
- The best arm is learned steps + refine:
  - about 480 tries per task, against about 800 for LEARN;
  - about 220 of 300 tasks solved, against about 160.
- But the gain is there from round 1 (better search). After that the curve stays noisy and mostly flat.

**Why the mean stays flat [POST-HOC look]:** the mean is driven by tasks that are never solved, because each one counts as 1500 tries.
- Tasks that do get solved get much cheaper. Median tries, rounds 2-4 vs 11-15:
  - refine arm: 41 → 15;
  - learned steps: 25 → 14;
  - LEARN: 124 → 56.
- The share of unsolved tasks barely moves: 26% → 24% in the refine arm. That tail sets the mean.
- So learning compounds on tasks that are easy once you have help. It does not compound on the hard tail.

## 2. Setup (as written in PASS_LINES.md; no pilot fixes were needed)
- **World:** exactly as in exe2.
  - 15 steps, fixed depth 3 or 4, 5 hidden 2-step motifs per seed.
  - Each round: 16 training + 4 held-out tasks; held-out tasks are tested first.
  - 15 rounds, 3 seeds, 1500 checks per task.
- **Gate fix (all arms):** the strict check now also has 30 long random lists (length 10-60).
- **Arms:**
  - **LEARN:** exe2's LEARN code, unchanged. The rerun matches exe2's numbers exactly for rounds 1-10.
  - **LSTEP (learned steps):**
    - Step ranker features: each step crossed with the output relations, the previous step, and the previous 2 steps.
    - Labels: every prefix of every solved chain. All steps are run on the probes; a step gets label 1 if it gives the solution's next prefix outputs. Plus 300 random dream chains. Retrained every round.
    - A node-value ranker also learns from solution paths. It is exe2's start ranker plus one feature: the share of probes already right.
    - Solver: best-first over (start, steps). Priority = value of the start + sum of the step scores.
  - **LSTEP_REF:** LSTEP + one refine. After 500 failed tries, every waiting node is rescored using its parent's failing outputs (the parent was already tried).
  - **LSTEP_REP:** LSTEP + one grown move per round. Each node expands only the top 6 plain steps plus the grown moves.

## 3. Results
**Mean tries per task (3 seeds averaged; an unsolved task counts as 1500):**

| arm | r1 | r2 | r3 | r4 | r5 | r6 | r7 | r8 | r9 | r10 | r11 | r12 | r13 | r14 | r15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| LEARN (exe2) | 1179 | 860 | 822 | 868 | 760 | 788 | 710 | 842 | 906 | 791 | 854 | 812 | 726 | 765 | 761 |
| LSTEP | 947 | 746 | 674 | 620 | 583 | 666 | 658 | 677 | 621 | 553 | 659 | 560 | 458 | 442 | 741 |
| LSTEP_REF | 970 | 634 | 516 | 572 | 415 | 521 | 501 | 484 | 396 | 454 | 523 | 435 | 486 | 445 | 590 |
| LSTEP_REP | 875 | 734 | 757 | 830 | 614 | 732 | 714 | 702 | 569 | 560 | 700 | 636 | 617 | 475 | 717 |

**Pass line per seed** (tries in rounds 2-4 → rounds 11-15, and the drop; S = solved per round in the same rounds, shown where it matters):

| arm | seed 0 | seed 1 | seed 2 | seeds passing |
|---|---|---|---|---|
| LEARN | 762→796 (-5%) | 914→856 (6%) | 875→699 (20%) | 0/3 FAIL |
| LSTEP | 492→573 (-16%) | 794→565 (**29%**; S 10.7→13.6) pass | 755→579 (23%) | 1/3 FAIL |
| LSTEP_REF | 460→443 (4%) | 641→524 (18%) | 621→519 (16%) | 0/3 FAIL |
| LSTEP_REP | 760→621 (18%) | 856→559 (**35%**; S 9.7→14.0) pass | 706→708 (0%) | 1/3 FAIL |

**Totals over 15 rounds (seed 0 / 1 / 2):**

| arm | solved (of 300) | held-out solved (of 60) | depth-4 solved (of 150) | reuse (solved from an archived start) | slope, rounds 2-15 (tries per round) |
|---|---|---|---|---|---|
| LEARN | 162 / 145 / 176 | 33 / 30 / 29 | 79 / 56 / 70 | 155 / 137 / 169 | -2 / +3 / -15 |
| LSTEP | 214 / 179 / 189 | 44 / 36 / 34 | 99 / 77 / 81 | 200 / 164 / 175 | +8 / -19 / -20 |
| LSTEP_REF | 240 / 212 / 217 | 48 / 38 / 43 | 112 / 97 / 100 | 220 / 196 / 199 | +3 / -9 / -9 |
| LSTEP_REP | 190 / 180 / 180 | 37 / 32 / 32 | 87 / 82 / 84 | 178 / 166 / 165 | -14 / -23 / -2 |

- **New arm vs LEARN, rounds 6-15:** all 3 new arms are cheaper in 3/3 seeds. LSTEP_REF: 436 / 523 / 491, against LEARN's 783 / 887 / 717.

**[POST-HOC] Where the effort goes (3 seeds pooled, rounds 2-4 → 11-15):**

| arm | mean tries, solved tasks only | median tries, solved tasks only | share unsolved |
|---|---|---|---|
| LEARN | 256 → 236 | 124 → 56 | 0.48 → 0.43 |
| LSTEP | 206 → 142 | 25 → 14 | 0.37 → 0.32 |
| LSTEP_REF | 247 → 172 | 41 → 15 | 0.26 → 0.24 |
| LSTEP_REP | 193 → 132 | 20 → 13 | 0.44 → 0.36 |

- **Late unsolved tasks (LSTEP_REF, rounds 11-15):** 73 in total, 48 of depth 4 and 25 of depth 3.
  - Examples: `first1 evens plus1`, `first3 len evens`, `plus1 first3 dedup sum`.
  - Many end in steps like len, sum or plus1, which the output relations describe poorly.
- **Round 15:** every new arm jumps up in round 15 (741, 590, 717); LEARN does not. I did not find the cause, and it hurts the pass line.

## 4. Grown moves
- **No gain from replace-grown:**
  - It solved fewer than plain learned steps: 550 vs 582 in total.
  - It was not cheaper in rounds 6-15: LSTEP_REP used more tries than LSTEP in 3/3 seeds (589 / 646 / 692 vs 563 / 618 / 630).
- **The grown moves do find the hidden motifs:** by round 15 they cover 3, 4 and 3 of the 5 motifs in seeds 0, 1 and 2. The other grown moves are just common pairs.
- **Bug in my counter:** "used_moves" is always 0, because winning chains are stored already broken into single steps. So I cannot say how often a move was in a winning chain.

## 5. C check
- 1224 distinct solved programs were checked on 3000+ fresh inputs of length 0-60.
- **1 wrong program:**
  - Where: seed 1, LSTEP_REF, round 6.
  - What: for the task `keeplt dedup first2` it found `keeplt first3 dedup first2`.
  - It is wrong on 118 inputs, for example [2,0,0,0,1].
- **Why the gate missed it, even with the 30 long lists:**
  - The program fails only when the first 3 kept items are all equal and a different item comes later.
  - Lists of length ≤ 4 cannot show that, because it needs 5 items.
  - The long lists hit it only by chance: few of them have small values and a big first item.
- This wrong program was later used as a start (its prefix `keeplt first3`) in 3 tasks of that arm. Those programs passed C.
- So "0 wrong in C" fails for this run: 0 wrong in seeds 0 and 2, 1 wrong in seed 1.

## 6. Cheat audit
- **Counts, in every arm and every seed:**
  - 0 held-out tasks in the archive before their test;
  - 0 archived programs with a held-out task's behaviour.
- Held-out tasks are tested first each round, against the rankers and the archive as they were then.
- Labels come only from archived solved chains, which were already tested. The hidden generator chains only build tasks and serve as the C reference.
- A node's own outputs are never used to rank it before it is tried. Refine uses only the parent's outputs, and the parent was already tried.
- **Not counted as tries** (same for every arm, and the same as exe1 and exe2):
  - making labels;
  - training the rankers;
  - scoring;
  - running archived starts on the probes to rank them.
- **Caveat:** the best-first solver is a different search from exe2's depth-first search. So part of the gain over LEARN comes from the search, not only from learning. Round 1, before anything is learned from tasks, already shows it: about 950 tries vs 1179.
- **Post-hoc items:**
  1. the "where the effort goes" table;
  2. the unsolved examples;
  3. the round-15 note.
- **Examples checked** (LSTEP, seed 1, round 13):
  - The reuse is real. For example, the held-out task `drop1 sortA drop1 drop1` was solved in 7 tries from the archived start `drop1 sortA drop1`.
  - Several found chains are reorderings with the same behaviour, for example `plus1 sortA drop1 first3` for `sortA drop1 first3 plus1`. C confirms them.

## 7. Verdict
- **Compounding at fixed depth (25% fall in 2 of 3 seeds): FAIL.**
  - LSTEP and LSTEP_REP pass in 1/3 seeds; LSTEP_REF and LEARN in 0/3.
  - There is also 1 wrong program in C.
- **Learning the step order: a real, clear gain at the same budget.**
  - It holds in 3/3 seeds, for all new arms.
  - The refine arm uses about 40% fewer tries than exe2 LEARN and solves about 35% more tasks.
- **Refine ("guess, check, rescore"):** best arm on effort and on solved count, but it has the flattest curve.
- **Replace-grown moves:** no gain over plain learned steps.
- **Main reason the mean stays flat [POST-HOC]:**
  - Tasks that get solved get much cheaper: the median falls 2-3 times.
  - But about a quarter to a third of tasks are never solved within 1500 tries, round after round, and they set the mean.

## 8. Next steps [PROPOSAL]
1. Go after the unsolved tail directly: better output-relation features for tasks that end in count, sum or len, or search backward from the target.
2. Fix the gate: add many long lists with small values (0..2) and a big first item.
3. Use median tries and solved share as the main measures. The mean with a 1500 cap mixes these two effects.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\exe3\)
- PASS_LINES.md. REPORT.md was refused, so this hand-back is the report.
- Code: lab\execB3.py, lab\sumB3.py.
- Result files in lab\res\:
  - exB3_s{0,1,2}.json and .log
  - exB3_summary.json
  - C checks: cB_exB3_s{0,1,2}.json and .log
