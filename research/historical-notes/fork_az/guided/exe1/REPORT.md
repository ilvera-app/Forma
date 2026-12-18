time: 2026-12-11T10:45:59.399Z
source: agent-afae6499d9f88e761.jsonl
(helper output, saved verbatim; not owner text)

# EXE1 report (11:27 to 11:46)

Write refused REPORT.md, so the full report is here. Work folder: `C:\Users\ilver\Desktop\AI\fork_az\guided\exe1\`. PASS_LINES.md was written before any run. [POST-HOC] marks changes made after a result was seen. jepa1c, sort3 and sort4 were not changed; I copied their code into `lab\`. I ran on CPU only, at BelowNormal, with at most 3 processes, and none of mine are still running. Disk C has 97 GB free. Milestone lines are in fork_az/MASTER.md.

## 1. Answer in plain words
**A. Guide that runs the partial program: it works on the main measure.**
- How it works: for each split, the guide runs only the split's first step on probe inputs, then looks at how close the children's outputs are to the target outputs.
- Mixed with the plain facts (EXEC+F), it beats every baseline in strict mode in 3 of 3 seeds:

| measure | EXEC+F | plain facts | fingerprint-nearest | random |
|---|---|---|---|---|
| rank of first good decision | 3.9 | 7.1 | 5.3 | about 30 |
| first proposal good (of 14) | 10-12 | 10 | 6 | 0.5 |
| tries to first good, probe cost included | 382 | 649 | 565 | about 2170 |

- **Dedup is still bad:** rank 13-40, while fingerprint-nearest gets 8. So pass line A4 FAILS.
- The run signals alone, with no learning (EXEC0), are worse than random: rank 49. They only help once a model learns which ones matter.
- 0 wrong in C on all 25 programs reached.

**B. Archive of solved programs used as starting points: no compounding. FAIL.**
- The archive keeps reach. Per round it solves 6-8 of 11 new tasks; without it, 1-2 of 11. Both arms get the same budget: 300 tries per task.
- The archived programs really are reused: 134 of 149 solved tasks started from one.
- But tries per new task never fall 3 rounds in a row. They stay flat or rise: mean 141 → 152 in run 2S, and 149 → 208 in run 1S, the pre-registered design with the stronger checker (curves in section 5).
- **Found on the way:** the first checker was too weak. Wrong programs got into the archive and were copied into later tasks; in one seed, one wrong program spread to 6 later tasks. So an archive copies errors as well as wins. With a stronger checker [POST-HOC], the curves were nearly the same and C found 0 wrong in 345 programs.

## 2. Test A setup
- **World:** jepa1c's 117 split decisions.
  - Training: the dense labels of 124 tasks.
  - Testing: 14 held-out tasks. These are the 7 fixed tasks (including dedup) and the 7 descending combos (including 4 descending-rank tasks).
- **Strict mode:** for each test task, every training task with the same behaviour is removed. The plain and fingerprint-nearest baselines are jepa1c's strict versions.
- **Partial program:** only the decision's first step, i.e. the cut or pivot partition (with header). It runs on 24 probe inputs from the task's own input domain, and the old correct program runs on each part.
- **Signals** (each = share of probes where it holds):
  - concat: some order of the children (each recursed, kept as is, or dropped) rebuilds the target output;
  - select: one child alone gives the target;
  - either: one child, or the rest, gives it;
  - inside: the answer values lie inside one part;
  - balance of part sizes (a cost signal);
  - empty parts;
  - a 4-bit "which signals are perfect" fingerprint.
- **Guide:** these signals, binned and crossed with the decision features, go into a logistic model.
- **Probe cost:** each task has 49 partial programs, so I count 49 extra tries per task.

## 3. Test A results (strict; seeds 0/1/2, then mean)

| guide | rank of first good | first proposal good (of 14) | tries to first good | tries incl. probe cost | dedup rank | descending-rank mean |
|---|---|---|---|---|---|---|
| random | ~30 | 0.5 | ~2170 | ~2170 | ~17 | ~26 |
| plain facts | 7.07 | 10 | 649 | 649 | 41 | 12.0 |
| fingerprint-nearest (FP-NN) | 5.29 | 6 | 565 | 565 | **8** | 3.5 |
| EXEC0 (signals, no learning) | 48.0 / 50.9 / 47.7 | 0 | ~2900 | ~2950 | 92-106 | 34 |
| EXEC (signals, learned) | 5.6 / 11.1 / 9.3 = 8.7 | 8 / 6 / 6 | 672 | 721 | 33 / 15 / 53 | 6.5 / 18.3 / 1.3 |
| **EXEC+F (named as main before running)** | **3.43 / 4.29 / 3.93 = 3.88** | **10 / 10 / 12** | **333** | **382** | 24 / 13 / 40 | 3.0 / 8.5 / 1.0 |
| EXEC+FG [POST-HOC, coordinator note: graded distance] | 4.21 / 3.79 / 4.00 = 4.0 | 8 / 11 / 12 | 306 | 355 | 29 / 9 / 39 | 4.0 / 8.3 / 1.0 |

- Plain and FP-NN have no randomness, so their three seeds give the same numbers.
- The seed effect on EXEC comes from the 24-probe set, and it is large. Example: r_desc_min_all ranks 9 / 30 / 1 under EXEC+F.
- The graded-distance feature added nothing (4.0 vs 3.9).

**Examples I looked at (seed 0):**
- sort, sort_nearly, sort_small: the top pick is the 3-way mid-pivot split. Good.
- median, ksmall, descending-rank: the top pick is a 3-way split with a changed parameter (pval). Good.
- search and the descending "exists" tasks: the top pick is the index-range split (prange). Good.
- dedup: the top pick is a pval split, which is wrong for dedup. The first good decision is at rank 24.

**Pass lines A**

| line | result |
|---|---|
| A1: EXEC+F rank lower than plain, FP-NN and random, 3/3 seeds | **PASS** (3.43 / 4.29 / 3.93 vs 7.07 / 5.29 / ~30) |
| A2: first proposal at least as good as plain, 3/3 | **PASS** (10, 10, 12 vs 10) |
| A3: tries incl. probe cost lower than plain and FP-NN | **PASS** (382 vs 649 / 565) |
| A4: dedup ≤ 8 AND descending-rank < 12, 3/3 | **FAIL**. Descending-rank passes (3.0, 8.5, 1.0); dedup fails (24, 13, 40). |
| A5: 0 wrong in C | **PASS**: 25 programs, 18.7k-70k inputs each, 0 wrong |

## 4. Test B setup
- **Programs:** a program is a chain of generic list steps. There are 15 steps: sort up, sort down, reverse, dedup, first 1/2/3, drop first, item 1, item 2, length, keep items smaller than the first, keep even, sum, +1.
  - Each step is a lab-language function.
  - The C check compares against a Python reference built from the task's hidden generator chain.
- **Concept ladder:** 7 rounds, each with 8 training tasks and 3 held-out tasks.
  - Round 1: chains of 2 steps.
  - Later rounds: an earlier task's chain plus 1 step ("near", 70%) or plus 2 steps ("far").
  - Every task has a unique behaviour. The mean depth of the generator chains grows from 2.0 to 5.9.
- **The two arms** get the same budget, the same guide and the same tasks:
  - ARCH starts from archived solved programs. They are ordered by graded fingerprint distance to the target outputs, then by cost class (chain length). The plain input is also a start.
  - NOARCH starts from the input only.
- **Search:** each start plus 1 step, in guide order; then guided deepening of up to 4 more steps.
- **Guide:** a logistic next-step ranker on facts about how the outputs relate. It trains on cheap dense labels: at every prefix of each solved chain, all 15 next steps are labelled by running them.
- **Held-out tasks** are tested at the start of each round, against the archive as it was then. Only after their test may they enter the archive.
- **Runs:**
  - Run 1 = the pre-registered design.
  - Run 2 [POST-HOC] = all (start, step) pairs ranked together (guide probability minus the start's distance), using up to 30 archived programs.
  - Runs 1S and 2S [POST-HOC] = runs 1 and 2 with the stronger checker (see section 6).
  - The tables below are from 1S and 2S. Runs 1 and 2 gave nearly the same curves.

## 5. Test B results (budget 300 tries per task)

**Mean tries per new task (training + held-out), rounds 1 to 7:**

| arm | seed 0 | seed 1 | seed 2 | mean |
|---|---|---|---|---|
| ARCH run 1S | 166, 104, 145, 173, 248, 274, 273 | 165, 171, 150, 194, 225, 183, 208 | 117, 121, 120, 108, 101, 182, 142 | 149, 132, 138, 158, 191, 213, 208 |
| ARCH run 2S [POST-HOC] | 158, 119, 125, 115, 187, 223, 187 | 159, 156, 144, 153, 197, 150, 128 | 104, 142, 149, 100, 102, 163, 141 | 141, 139, 139, 123, 162, 179, 152 |
| NOARCH | 66, 173, 270, 292, 292, 281, 284 | 95, 215, 291, 277, 255, 268, 270 | 76, 202, 264, 255, 232, 286, 280 | 79, 197, 275, 275, 260, 278, 278 |

**Solved per round (of 11), with held-out solved (of 3) in brackets:**

| arm | seed 0 | seed 1 | seed 2 |
|---|---|---|---|
| ARCH 2S | 7, 8, 8, 9, 5, 3, 5 (2, 2, 1, 3, 2, 0, 2) | 8, 6, 7, 6, 6, 7, 7 (2, 2, 1, 1, 2, 1, 2) | 8, 7, 7, 10, 9, 8, 8 (2, 1, 3, 3, 2, 2, 2) |
| NOARCH | 11, 7, 2, 2, 1, 1, 1 (3, 3, 0, 1, 0, 0, 0) | 11, 5, 1, 1, 2, 3, 2 (3, 2, 0, 0, 0, 0, 0) | 11, 7, 2, 2, 3, 1, 2 (3, 1, 0, 1, 0, 0, 0) |

**Near vs far tasks, all rounds (per seed 0 / 1 / 2):**

| arm | near: tries | near: share solved | far: tries | far: share solved |
|---|---|---|---|---|
| ARCH 2S | 160 / 134 / 126 | .58 / .68 / .77 | 159 / 197 / 147 | .57 / .41 / .68 |
| NOARCH | 259 / 252 / 236 | .22 / .25 / .34 | 273 / 284 / 288 | .20 / .14 / .09 |

**Reuse count** (solved tasks whose winning start was an archived program):
- ARCH 2S: 39/45, 43/47, 52/57.
- ARCH 1S: 24/30, 30/34, 43/49.
- So the archived programs really are used, unlike in "Library Learning Doesn't".

**Tries at a fixed depth, by round (ARCH 2S, 3 seeds pooled):**
- Depth 3: 109, 169, 142, 129, 126, 2.
- Depth 4: 207, 61, 172, 188, 170, 120.
- There is no steady fall. NOARCH at depth 4: 230-277 in every round.

**Pass lines B**

| line | result |
|---|---|
| B1: ARCH tries fall 3 rounds in a row, and the last 2 rounds stay below round 1, in ≥ 2/3 seeds | **FAIL**: 0 of 3 seeds, in every run (1, 2, 1S, 2S) |
| B2: held-out solved, ARCH ≥ NOARCH in every round | **FAIL** in round 1 (6 vs 9) and round 2 (5 vs 6): early on, the extra starts cost tries. From round 3 to 7, ARCH wins every round (2S: 5-8 vs 0-1 per round, summed over seeds). |
| B3: 0 wrong in C | **FAIL in the pre-registered runs** (1-8 wrong programs per seed). **PASS after the [POST-HOC] stronger checker**: 0 wrong in 345 programs, 3k+ inputs each. |
| B4: no held-out task in the archive before its test; no archived program with the same behaviour as a held-out task | **PASS**: 0 and 0 in every run and seed |

## 6. The wrong-program finding (B3)
- The first checker used 24 probes plus 40 random tests. It accepted `plus1 → first2 → evens` for the real task `plus1 → first2 → dedup → evens`. These differ only when the first two items are equal.
- In run 2, seed 1, this wrong program became a starting point. 6 later tasks were built on top of it, and all were wrong in C (329 wrong inputs each).
- Fix [POST-HOC]: add every list of length ≤ 4 over the values 0..3 to the tests. After that: 0 wrong.
- Lesson: an archive needs a strict gate. With a weak checker, errors compound too.

## 7. Cheat audit
- **A, held-out labels:** training rows come only from the 124 training tasks. Strict mode also removes every same-behaviour training task.
- **A, does the signal leak the answer? Partly, by design.**
  - The concat and either signals are a cheap 24-probe version of the first check the labeller runs. So the guide does a small part of the labeller's work.
  - That is the point of a run-based guide, and its cost is counted (+49 tries per task).
  - It does not see the cost judge or the recursive build, and those decide most "not good" labels. That is why the signals without learning are worse than random.
- **A:** the fingerprint-nearest baseline uses the task's full behaviour fingerprint, and it is still the best on dedup.
- **B, held-out tasks:** none was in the archive before its test (counted: 0). No archived program ever had a held-out task's fingerprint (counted: 0; guaranteed because every task's behaviour is unique).
- **B, does the fingerprint leak the answer?** The target fingerprint is the task's own outputs on the probes. It plays the role of the slow program: it is the spec, not the answer chain. But in this toy world the output shape gives away a lot about the last step (a length → `len`, one number → `sum`). So the world's design helps the distance ordering.
- **B, equal compute:** both arms get exactly 300 checks per task. Ordering the archive uses saved outputs and is not counted as tries.
- **Post-hoc changes:**
  1. A: the graded-distance variant EXEC+FG, from the coordinator's note, added after the A results were seen.
  2. B run 2: ranking (start, step) pairs together, after the seed-0 pilot.
  3. B runs 1S and 2S: the stronger checker, after the C check found wrong programs.
  - The pre-registered results are reported next to each of these.
- **Limits:**
  - A: 14 test tasks and 24 probes, so the seed noise is large.
  - B: a toy world of 15 steps. Depth grows by design, so flat tries while depth rises from 2 to 6 is not nothing, but it is not the fall the pass line asked for.

## 8. Verdict
- **A:** on this split world, the best guide so far runs the partial program on probes and learns which signals matter: rank 3.9 against 5.3-7.1, with 0 wrong. It does not fix dedup, where the plain behaviour fingerprint is still best.
- **B:** the archive gives reach: it keeps solving deeper tasks that the loop without an archive cannot, and its programs are truly reused. But it does not lower the effort per task over rounds. There is no compounding of effort. FAIL.

## 9. Next steps [PROPOSAL]
1. A: combine EXEC+F with the fingerprint-nearest prior. They fail on different tasks: EXEC+F on dedup, fingerprint-nearest on sort.
2. A: use more probes, because 24 gives large seed noise. Add a cheap cost signal by running the first step at a larger input size.
3. B: order the archive with a learned model, trained on which archived program solved which task (cheap labels), not only by output distance. Effort stays flat because the distance order does not get better as the archive grows.
4. B: keep the strict checker as the gate into the archive. Re-check old archive entries whenever a new counterexample is found.
5. B: test compounding at a fixed depth over more rounds, so that rising difficulty cannot hide a fall.

## Files (all in C:\Users\ilver\Desktop\AI\fork_az\guided\exe1\)
- PASS_LINES.md. REPORT.md was refused; this hand-back is the report.
- New code in `lab\`: the other files are copies of jepa1c code.
  - execA.py: the run signals and guide evaluation.
  - cA.py: the C check for A.
  - execB.py: the ladder, archive and solver.
  - cB.py: the language chains and C check for B.
  - sumB.py: the B summary.
- `lab\res\`:
  - exA_feats_s*.json, exA_eval.json, exA_eval_run1.json (before the FG variant), exA_eval.log, exA_firstgood.json, cA.json, cA.log.
  - exB_s* (run 1), exBJ_s* (run 2), exBS_s* and exBJS_s* (stronger checker), exB_pilot_s0.json, cB_*.json, exB_summary_*.json.
