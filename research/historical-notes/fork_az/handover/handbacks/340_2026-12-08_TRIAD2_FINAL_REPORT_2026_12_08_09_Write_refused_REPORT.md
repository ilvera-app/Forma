time: 2026-12-08T23:54:20.872Z
source: agent-a2d86f2d2b144345b.jsonl
(helper output, saved verbatim; not owner text)

# TRIAD2 FINAL REPORT (2026-12-08/09). Write refused REPORT.md, so the full report is here. Code and logs are in C:\Users\ilver\Desktop\AI\fork_az\guided\triad2\ (t2.py, eng2.py, laws.py, ladder.py, analyze.py, h2h.py, PASS_LINES.md, progress_*.md, analysis.md, h2h_triad1_test.txt). I appended one line to MASTER.md section 6.

## One line
The owner's three-player loop (teacher gives lessons, solver searches and experiments, judge predicts the best possible size and focuses effort) runs end to end, and every program is exactly checked (0 wrong in all arms and rounds).
- The judge works: it guesses the best possible size within +-1 for 87-95% of test tasks.
- The solver's experiment moves are a big win: gap 1.3 vs 10.6 without them.
- The teacher did not help: lessons given at plateaus were no better than no lessons, and worse than random lessons.
- Judge focus gave a smaller gap on solved tasks but no better overall score.
- Pass lines: P3 and P6 pass. P1, P2, P4 and P5 FAIL.

## What was built
The setting is the closed exact boolean world: 6 inputs, not/and/or/xor, size = tree nodes, exact optimum from the exhaustive ladder up to size 14.
- **TEACHER** is a lesson giver. Lesson types:
  - LAW_TB: 44 textbook laws, each re-verified exhaustively.
  - LAW_SELF: laws mined from the solver's own verified improvements, re-verified.
  - OPS: derived operators andn/orn/xnor/nand/nor, with exact cost.
  - MACRO: sub-functions reused most in best solutions, added as search pieces.
  - FAMILY: practice family = (size band, number of inputs), chosen from the judge's struggle map.
  - STD: a tighter exact standard (tolerance 1 to 0).
  - Round 1 gives the standard. After that it teaches only at a plateau: slope of VAL quality and VAL solved rate over the last 3 rounds <= 0.005 per round, with a 3-round cooldown.
  - It gives 2 lessons per trigger, chosen by a bandit over lesson types. Reward = change of VAL score 3 rounds later, with separate stats for context "search" or "quality". Every lesson is logged with its measured effect.
- **SOLVER** is guided search (ZERO3 mixed expansion, net retrained each round on its own best verified solutions) plus experiments. Every candidate is verified exactly:
  - bounded re-search below the best size;
  - swapping in equivalent sub-functions from a piece store;
  - re-synthesising a sub-term;
  - Shannon / positive Davio / negative Davio forms;
  - recombination (xor split by hash, and/or split with don't-cares);
  - rewriting with known laws in random order, including sideways and uphill moves.
  - A landscape of up to 12 programs per task is kept. Operator choice follows measured success.
- **JUDGE**:
  - (a) A task filter for trivial, duplicate and leaked tasks.
  - (b) Solution quality, anchored by 2 exact evaluators.
  - (c) Headroom: a gradient-boosted model predicts gap = found size - exact optimum from search-state features. It is trained only on a fresh AUDIT sample each round (ladder functions, never test/val) and refit each round after the net is retrained. The uncertainty interval comes from out-of-fold residuals.
  - (d) A struggle map by (optimum band, inputs).
  - (e) Focus: pooled extra compute goes to the tasks with the largest predicted gap per node, and a task stops when predicted gap + upper residual < tolerance + 0.35.
- **Measures**:
  - TEST = 168 ladder functions, sizes 8..14, 24 each, never used for any decision.
  - VAL = 112 other ladder functions, used for the teacher's signals only.
  - BIG = 60 random circuits of nominal size 15..20, equality only, every 4th round.
  - Task score U = 0 if unsolved, else max(0, 1 - gap/3).
  - Budget per task: 20k first-pass nodes + 30k extra (pooled in focus arms). About 46k nodes per task were used in every arm (equal compute).

## Deviations (plain)
- Test is 168 and val is 112 (the pass-line text said 210 and 140; I edited it before any result).
- There are 16 rounds of 3-5 minutes, not 25 rounds of 25 minutes. Controls have 1 seed; MAIN has 2 seeds.
- Not built: the integer world; "new primitive sets" exist only as the 5 derived operators; the intent families are size/inputs clusters, not true partial tables with don't-cares; no random-mutation operator; no DNF form; no ZERO3 re-run (its numbers are quoted from its report).
- The first NE launch stalled in an endless loop on trivial tasks. Only the single-operator arm could hit that bug.
  - I killed NE, fixed it (task marked exhausted; "found again at same size" no longer counts as success) and re-ran NE from round 1.
  - MAIN, NF, NT and SH ran on the code before that fix. The fix cannot change their results except through the "same size counts as success" counter. I did not re-run them.
- MAIN0, NT and SH are identical until the first plateau (same seeds), by design.
- The bandit's measured lesson effect includes the common upward trend of all arms.
- MAIN0's lessons were only outside facts (textbook laws, derived operators). Its bandit never reached LAW_SELF or MACRO.
- Other agents' runs (nerv1/t2n, zero5) were using the CPU at the same time. TRIAD1 queues were still running, but I started the full runs only at 22:40 (3 hours after my start).

## Per-round TEST score U (hard test, 168 tasks)
| r | MAIN0 | MAIN1 | NT | NF | NE | SH |
|---|---|---|---|---|---|---|
| 1 | .054 | .024 | .054 | .054 | .014 | .054 |
| 2 | .101 | .067 | .101 | .067 | .010 | .101 |
| 3 | .091 | .121 | .091 | .099 | .012 | .091 |
| 4 | .129 | .113 | .129 | .107 | .006 | .129 |
| 5 | .135 | .091 | .135 | .131 | .010 | .135 |
| 6 | .117 | .115 | .147 | .147 | .024 | .151 |
| 7 | .141 | .139 | .145 | .161 | .020 | .135 |
| 8 | .141 | .137 | .157 | .165 | .026 | .175 |
| 9 | .137 | .137 | .171 | .171 | .030 | .183 |
| 10 | .179 | .185 | .177 | .137 | .030 | .187 |
| 11 | .175 | .187 | .190 | .173 | .020 | .185 |
| 12 | .151 | .200 | .177 | .175 | .020 | .141 |
| 13 | .200 | .159 | .200 | .151 | .030 | .204 |
| 14 | .206 | .167 | .181 | .183 | .020 | .202 |
| 15 | .165 | .171 | .216 | .173 | .016 | .131 |
| 16 | .192 | .179 | .204 | .181 | .022 | .224 |

- **Quality gap** (found size - optimum, solved tasks), rounds 1 / 4 / 8 / 12 / 16:
  - MAIN0 7.6 / 2.6 / 2.6 / 2.1 / 1.3
  - MAIN1 10.2 / 1.8 / 2.2 / 1.5 / 1.8
  - NT 7.6 / 2.6 / 2.4 / 1.5 / 1.0
  - NF 7.6 / 4.5 / 4.7 / 2.9 / 1.7
  - NE 11.3 / 10.5 / 13.7 / 10.7 / 10.6
  - SH 7.6 / 2.6 / 1.9 / 2.8 / 1.6
- **Solved share at round 16**: MAIN .29 / .33, NT .30, NF .30, NE .38, SH .42.
- **Share within +0 / +1 / +2 of optimum at round 16**:
  - MAIN0 .48 / .71 / .83
  - MAIN1 .25 / .55 / .80
  - NT .50 / .72 / .84
  - NF .41 / .61 / .76
  - NE .03 / .05 / .09
  - SH .35 / .48 / .76
- **Mean of last 4 rounds (post hoc)**:
  - TEST U: MAIN0 .191, MAIN1 .169, NT .200, NF .172, NE .022, SH .190.
  - Gap: MAIN 1.45 / 1.82, NT 1.42, NF 2.30, NE 9.44, SH 1.87.
- **VAL U at round 16**: MAIN .214 / .244, NT .280, NF .173, NE .048, SH .265.
- **BIG at round 16**: solved .80 / .73. Found size is about 0.44 of nominal; the circuits are bloated, so this says little.

## Pass lines
| line | result | verdict |
|---|---|---|
| P1: MAIN beats NF and NE, paired 95% bound > 0 | vs NE +0.164 [+0.128, +0.201]; vs NF +0.005 [-0.029, +0.039] | FAIL (NF not beaten) |
| P2: triggers at plateau; curve resumes within 3 rounds in >= 60% and above the virtual-trigger baseline | 3 triggers (rounds 6 and 11 in seed 0, round 13 in seed 1), 3/3 resumed. The NT curve gives 1 virtual trigger, 1/1 | FAIL (equal to baseline, n tiny). All arms rise anyway, so "resume" proves nothing |
| P3: headroom within +-1 for >= 80%, interval cover 70-90% | last 6 rounds pooled: within +-1 0.87 / 0.95; cover 0.78 / 0.80; audit out-of-sample within +-1 0.86 / 0.92 | PASS |
| P4: MAIN beats SH and NT | vs NT -0.019 [-0.052, +0.014]; vs SH -0.039 [-0.074, -0.002] | FAIL (shuffled lessons were significantly better) |
| P5: focus puts more compute on large predicted gap, and gives a smaller gap than NF | nodes per task, predicted gap >= 1 vs < 1: MAIN0 242k vs 29k, MAIN1 138k vs 19k, NF 41k vs 40k. Gap among tasks both solved: 1.09 vs 1.40 and 1.13 vs 1.56 (n 35-39). Overall U not better, fewer solved | compute part PASS; quality part = P1 vs NF FAIL, so FAIL |
| P6: leaks and wrong answers | 0 test/val/BIG targets in practice or lessons (excluded by construction). The piece store refused about 48k inserts of sub-functions equal to an eval target. 0 wrong programs by the second evaluator, all arms and rounds. 0 law rewrites changed behaviour | PASS |

## Lessons and measured effects
VAL U change 3 rounds later; this includes the common upward trend.
- MAIN0: R6 LAW_TB +0.065 and OPS +0.065; R11 OPS +0.042 and LAW_TB +0.042.
- MAIN1: R13 OPS +0.015 and MACRO +0.015.
- Two lessons per trigger share one measured number, so single effects cannot be separated. NT (no lessons) rose by similar amounts.
- Operator successes / tries in MAIN0 at the end:

| operator | successes | tries |
|---|---|---|
| law | 62 | 4,720 |
| forms | 405 | 23k |
| recomb | 278 | 14k |
| sub | 223 | 15k |
| bounded | 93 | 15k |
| resyn | 49 | 14k |

  Forms is cheap and strong.
- AID index (items from outside facts / all items): MAIN0 28/28 = 1.00; MAIN1 4/10 = 0.40 (its 6 macros came from its own verified results); SH 12/27.

## What the numbers say
- **Experimentation matters.** Without the experiment moves (NE), solved programs stay about 10 nodes above optimum; with them, about 1-2, at equal compute. This is the strongest result. NE keeps bounded re-search, so it is the "solver only guided search" arm.
- **Judge focus (MAIN vs NF).** It puts compute where the gap is, and the gap on solved tasks is smaller. But it spends less on unsolved tasks, so fewer are solved and the combined score is the same. Not a win by the pass line.
- **Teacher lessons.** No measurable gain. They may even slow the search, because extra pieces and operators make each expansion bigger.
  - Limits: 3 triggers in 2 seeds, 1 seed per control, and seed noise of about 0.03 in U. A gain of +0.02 could be hidden.
- **Head-to-head on TRIAD1's own test** (192 random circuits, nominal 9..20, equality only; I used about 40-50k nodes per task):

| run | solved of 192 |
|---|---|
| TRIAD2 MAIN | 116 (both seeds) |
| TRIAD2 NT | 144 |
| TRIAD2 SH | 133 |
| TRIAD2 NE | 123 |
| TRIAD2 NF | 118 |
| TRIAD1 M0 (round 32) | 183 |
| TRIAD1 M1 (round 32) | 184 |
| TRIAD1 fixed source F0 (round 32) | 187 |

  - So TRIAD2 solves far fewer. It trained 16 rounds on 150 tasks and its solver is much weaker at plain solving than TRIAD1 and ZERO3. ZERO3 solved 306/360 hard tasks at 60k nodes; TRIAD2 solves about 0.30 of hard test tasks at about 50k.
  - TRIAD2 adds a measure TRIAD1 lacks, the gap to the exact optimum. Its teacher and judge-focus parts did not beat controls here.
  - 4 of the 192 TRIAD1 test functions also appeared in TRIAD2 practice by chance (small random functions).
- **Plain verdict for the owner.** "Judge says how good it can get; solver keeps improving until near ideal" is real and measurable. "Teacher teaches more when learning slows and learns what to teach" showed no gain in this small test.

## Not run / next (proposals, untested)
- Longer runs (25+ rounds, more seeds).
- The integer world.
- True partial-table families.
- A teacher that credits one lesson at a time.
- A separate budget for unsolved tasks inside judge focus, to fix the trade-off above.
- Re-running MAIN, NF, NT and SH on the fixed code.

