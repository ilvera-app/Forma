time: 2026-12-11T11:58:23.806Z
source: agent-ad8ac55c1c35934bd.jsonl
(helper output, saved verbatim; not owner text)

# EXE4 report (12:27 to 12:57)

The Write tool refused REPORT.md, so the full report is here.

- **Work folder:** C:\Users\ilver\Desktop\AI\fork_az\guided\exe4\
- I wrote PASS_LINES.md before any run. One pilot change was made before the main run; it is written there.
- **New code:**
  - lab\execB4.py (the pre-registered arms)
  - lab\execB4p.py (the post-hoc arms)
  - lab\sumB4.py
- The rest of lab\ is an unchanged copy of exe3's lab. I did not edit exe3.
- CPU only, BelowNormal priority, at most 3 processes of mine. None are still running; the 2 python gen.py processes that are running belong to the other agent.
- Milestone lines are in fork_az/MASTER.md.

## 1. Answer in plain words
**PASS: FAIL for every arm.**
- The line was: in 2 of 3 seeds, from rounds 2-4 to rounds 11-15, the unsolved share falls by a third AND median tries fall 25%.
- Seeds passing: REF 1/3, BACK 0/3, BACKNUM 1/3.
- **C check: 0 wrong in 2220 solved programs**, with the stronger gate. That part of the line holds.

**The tail is the number-output tasks**, whose last step is `sum` or `len`:
- REF leaves 79% of them unsolved, against 10-14% of other tasks.
- They are about 2/3 of all unsolved tasks: `sum` 85 of 98 unsolved, `len` 33 of 42.
- **In no arm does the unsolved share of number tasks fall over the rounds.** Learning does not compound on them.
- Other tasks improve a little over the rounds (REF: 0.14 → 0.10 unsolved).

**What helped is a better starting level, not compounding:**
- **Number features (BACKNUM):** unsolved `sum` tasks fall from 85 to 57 of 98.
- **[POST-HOC] NUMTAIL_OE**, two changes together:
  1. For number targets, every tried node also tries node + sum (or len). This counts as a try.
  2. A node whose outputs equal an earlier node's outputs is not expanded.
- With both, the unsolved share falls from 0.23 to 0.12 (rounds 2-15, 3 seeds pooled). Solved rises from about 225 to about 261 of 300 per seed.
- But that gain is already there in round 1. It is better search, not compounding: this arm also passes only 1/3 seeds.

## 2. Setup
**World:** same as exe2 and exe3.
- 15 steps, depth 3 or 4, 5 hidden motifs per seed.
- 15 rounds, each with 16 training + 4 held-out tasks. Held-out tasks are tested first.
- 3 seeds, 1500 tries per task.

**Gate (all arms), stronger than exe3:** the exe3 gate, plus:
- 60 long lists with values 0..2 and a big first item;
- all lists of length ≤ 6 over 0..2.

**Arms:**
- **REF:** exe3 LSTEP_REF, unchanged.
- **BACK:** REF + a backward step.
  - Rules look only at the target outputs and list which last 1-2 steps could give them. For example, sortA gives ascending lists, and len or sum give one number.
  - A learned tail ranker orders these tails. Labels are hindsight: from solved chains and from random dream chains. It is retrained every round.
  - The top 3 two-step tails become one extra "macro" child of every tried node. It counts as a try when it is popped.
- **BACKNUM:** BACK + number features in the step ranker and the tail ranker. The features compare the output with the input's length, sum, count of evens or odds, max, first item and distinct count.

**Pilot change** (made before the main run, written in PASS_LINES):
- First design: try the top 2 tails on every node, with every check counted.
- That cost 3 tries per node. Round 1 solved 5/20 against 10/20 for REF, so I switched to the macro child.

**POST-HOC arms** (designed after seeing the REF and BACK results; not part of the PASS):
- **NUMTAIL:** when every target output is one number, every tried node also tries node + the best one-step tail (usually sum or len), counted as 1 try.
  - How close that comes to the target (exact share and number distance) becomes a feature of the node. It ranks the node's children from the start.
- **NUMTAIL_OE:** NUMTAIL + do not expand a tried node whose probe outputs equal those of an earlier tried node.

## 3. Results
**Pre-registered line per seed.** U = share of tasks unsolved; M = median tries over all tasks, with an unsolved task counted as 1500. Each cell shows rounds 2-4 → rounds 11-15.

| arm | seed 0 | seed 1 | seed 2 | seeds passing |
|---|---|---|---|---|
| REF | U .17→.19, M 90→55 | U .30→.19, M 436→48 **pass** | U .32→.26, M 220→49 | 1/3 FAIL |
| BACK | U .17→.18, M 138→44 | U .37→.31, M 558→59 | U .38→.28, M 272→40 | 0/3 FAIL |
| BACKNUM | U .18→.18, M 82→68 | U .38→.22, M 262→55 **pass** | U .15→.18, M 89→32 | 1/3 FAIL |
| NUMTAIL [P-H] | U .13→.13, M 74→38 | U .27→.17, M 150→58 **pass** | U .28→.19 (fell 32%, needed 33%), M 94→58 | 1/3 |
| NUMTAIL_OE [P-H] | U .10→.15, M 58→41 | U .15→.10, M 134→22 **pass** | U .17→.12, M 85→40 | 1/3 |

- The median falls by 25% in almost every case (14 of 15). It is the unsolved share that fails.

**Pooled over 3 seeds** (U / M):

| arm | r2-4 | r11-15 | r2-15 | r15 | solved of 300 (s0/s1/s2) |
|---|---|---|---|---|---|
| REF | .26/192 | .21/51 | .23/67 | .27/460 | 240/218/217 |
| BACK | .31/248 | .26/44 | .26/66 | .35/74 | 238/203/211 |
| BACKNUM | .24/100 | .19/50 | .20/56 | .27/118 | 240/214/249 |
| NUMTAIL [P-H] | .23/98 | .16/50 | .19/65 | .22/114 | 249/225/229 |
| NUMTAIL_OE [P-H] | .14/85 | .12/34 | .12/39 | .17/118 | 267/261/254 |

**Mean tries per round** (3 seeds averaged):

| arm | r1 | r2 | r3 | r4 | r5 | r6 | r7 | r8 | r9 | r10 | r11 | r12 | r13 | r14 | r15 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| REF | 970 | 634 | 516 | 572 | 415 | 522 | 500 | 483 | 426 | 465 | 529 | 421 | 424 | 399 | 582 |
| BACK | 819 | 626 | 559 | 659 | 468 | 542 | 517 | 575 | 406 | 522 | 478 | 388 | 457 | 454 | 630 |
| BACKNUM | 744 | 461 | 483 | 588 | 349 | 511 | 479 | 573 | 386 | 418 | 411 | 407 | 444 | 361 | 560 |
| NUMTAIL [P-H] | 986 | 641 | 497 | 393 | 414 | 518 | 461 | 511 | 411 | 332 | 399 | 341 | 421 | 364 | 531 |
| NUMTAIL_OE [P-H] | 683 | 477 | 336 | 401 | 346 | 375 | 326 | 375 | 265 | 264 | 297 | 331 | 309 | 303 | 422 |

**[POST-HOC] Unsolved share by task kind** (pooled; a number task is one whose last step is sum or len):

| arm | number r2-4 | number r11-15 | other r2-4 | other r11-15 |
|---|---|---|---|---|
| REF | .79 | .80 | .14 | .10 |
| BACK | .94 | .90 | .16 | .13 |
| BACKNUM | .56 | .60 | .16 | .11 |
| NUMTAIL | .62 | .60 | .14 | .08 |
| NUMTAIL_OE | .41 | .46 | .08 | .06 |

- There are 34 number tasks in rounds 2-4 and 50 in rounds 11-15.
- The mix of task kinds also changes between the two windows. In seed 1, number tasks are 12 of 60 in rounds 2-4 and 22 of 100 in rounds 11-15. So the window comparison is partly about the task mix.

## 4. Why BACK did not help
- On number targets, the 2-step tail macros give no guidance for the steps before the tail: every list looks equally far from one number.
- The macros also add branches to the search. This is the same lesson as the grown moves in exe2 and exe3.
- Diagnostic, read from the hidden chain only after each search ended: the tail ranker's picks contained the real last 2 steps in 77-106 of 300 tasks per seed.

## 5. Round-15 jump
- **It repeats:** REF, BACK and BACKNUM average 582, 630 and 560 tries in round 15, against about 360-460 in rounds 12-14.
- REF's seed-0 round 15 is 584.0 tries, identical to exe3. Same world, same code, deterministic. So the same tasks are being solved; nothing is decaying.
- **[POST-HOC] cause: the task mix.**
  - Seed 1's round 15 has 6 of 20 number tasks, the most of any round in that seed.
  - Seed 0's round 15 has 4 tasks with sum or len at the end or inside the chain.
- So it comes from which tasks were drawn, not from learning getting worse.

## 6. C check
- Every solved program of all 5 arms was printed to C, compiled with gcc, and run on 3000+ fresh inputs of length 0-60. The reference is the hidden generator chain.
- **0 wrong in 2220 programs:**
  - main runs: 474 + 458 + 506;
  - NUMTAIL_OE: 267 + 261 + 254.
- The exe3 failure kind (keeplt first3 ...) did not come back.
- **Examples checked:**
  - `dedup keeplt first2 sum` was found for `keeplt dedup first2 sum`.
  - `sortA plus1 drop1 sum` was found for `sortA drop1 plus1 sum`.
  - These are true reorderings with the same behaviour, and C confirms them.

## 7. Cheat audit
**Counts, in every arm and every seed:**
- 0 held-out tasks in the archive before their test;
- 0 archived programs with a held-out task's behaviour.

**Does the backward inversion use anything beyond the spec? No.**
- The tail rules see only the target probe outputs.
- The tail ranker's features use the target outputs and the probe inputs.
- Its labels come from archived solved chains and dream chains.
- The generator chain is read only for the diagnostic `diag_tail_hit`, after the search for that task has ended. It never feeds the search.

**How tries are counted:**
- Macro children and node+tail checks are counted as tries.
- Tail-closeness features are used only for a node+tail that was actually tried. The pilot change removed an earlier use of outputs that had not been tried.
- In the output-dedup arm, every popped node still counts as a try, including the duplicates that are not expanded.

**Not counted** (same as exe3, for every arm): making labels, training the rankers, scoring, and running archived starts on the probes.

**POST-HOC items:**
1. the NUMTAIL and NUMTAIL_OE arms;
2. the split by task kind;
3. the round-15 cause;
4. the examples.

**Caveat:** most of NUMTAIL_OE's gain is better search. Its round 1 already costs 683 tries against 970 for REF. It is not evidence of compounding.

## 8. Verdict
- **Compounding (pre-registered): FAIL.** No arm passes more than 1 of 3 seeds. 0 wrong in C.
- **The unsolved tail is the number-output tasks (sum/len).** Their unsolved share stays flat across rounds in every arm.
- **Number features** shrink that tail once: unsolved sum tasks go from 85 to 57 of 98.
- **[POST-HOC] number-tail checks + output dedup** halve the overall unsolved share at the same budget (0.23 → 0.12), from round 1 on.

## 9. Next steps [PROPOSAL]
1. Pre-register NUMTAIL_OE as a new arm and test it on fresh seeds.
2. To get compounding on number tasks, learn a "pre-target" ranker: which list shape gives the right sum or len. It would use hindsight pairs of (the list before the sum, the target number).
3. Judge compounding with the task mix held fixed: compare the same kind of task across rounds, or keep the share of number tasks the same in every round.

## Files (C:\Users\ilver\Desktop\AI\fork_az\guided\exe4\)
- PASS_LINES.md. REPORT.md was refused, so this hand-back is the report.
- Code: lab\execB4.py, lab\execB4p.py, lab\sumB4.py.
- Result files in lab\res\:
  - main run: exB4_s{0,1,2}.json and .log
  - NUMTAIL: exB4p_s*.json
  - NUMTAIL_OE: exB4p_oe_s*.json
  - all arms merged: exB4all2_s*.json
  - summaries: sumB4.txt, sumB4all2.txt
  - C checks: cB_exB4.log, cB_exB4oe.log, cB_*.json
