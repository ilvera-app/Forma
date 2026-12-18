time: 2026-12-08T19:01:25.505Z
source: agent-ae7653d9d91515fd5.jsonl
(helper output, saved verbatim; not owner text)

# BR2 REPORT: does the system know what it knows? (2026-12-08). Plain words.
The Write tool refused to create REPORT.md, so the full report is here. The MASTER.md line was appended (section 6, end). The pass lines were written first: fork_az/guided/br2/PASS_LINES.md. Tables: br2/out/an1.md (calibration, conformal), an2.md (questions), an3.md (knowledge ask), an4.md (aid curve), an5.md (which is better). Code is in br2/ (system2 was copied, not changed). No process of mine is running.

## One line
The system knows very well when it has no answer (AUC 0.93-0.95). It uses this to stop asking: 36% fewer human questions per success on T1 (about 68% fewer on T2/T3), for about 1 point less success.
It does NOT know well whether a delivery is right (AUC 0.66-0.78, ECE 0.08-0.12). The pass lines (AUC 0.85, ECE 0.05) FAIL.
Aid falls with memory, but self-assessment does not make it fall faster than always-ask (A1 FAIL). Aid per success falls 169 -> 59 for always-ask and 92 -> 43 for the self-assessed system. The self-assessed one starts lower and falls less.

## Pass lines (nothing rounded)
| line | needed | got | result |
|---|---|---|---|
| C1 ECE <= 0.05 on T1, T2, T3 | each | best learner (boosted trees + piece history): 0.103 / 0.081 / 0.117. The only cell near the line is 0.058, on E held-out. | FAIL |
| C2 AUC >= 0.85 | each | 0.748 / 0.776 / 0.655. Best of any learner per set: 0.748 / 0.792 / 0.683. | FAIL |
| C3 T1 success >= SYS2 gate + 3.0 at same wrong | +3.0 | +0.4 [-1.2,+2.0]. Learners that look like +2.5 to +3.3 have higher wrong (7.8-8.6 vs 5.7). At matched wrong 5% (retrospective): 31.8 vs 31.4. | FAIL |
| C4 conformal: coverage >= 87% each set, mean size <= 3 | alpha 0.10 | gap sets: 94.2 / 93.1 / 92.1 coverage, size 1.29 / 1.38 / 1.47. Top-3 classes: 96.9 / 97.1 / 96.4, size 3.0. | PASS (limits below) |
| C5 leak: no name words and no history loses <= 3 points; shuffled AUC <= 0.55 | both | loses 2.9 (32.2 -> 29.3). Shuffled AUC 0.477 / 0.560 / 0.453, so T2 is 0.01 over. | FAIL (by 0.01) |
| V1 questions per success -20% at wrong ~5%; success not > 1 lower | | learned give-up rule: ratio 0.64 [0.56,0.70] on T1; success -0.8 [-1.6,-0.3] | PASS (point estimate; the success interval reaches -1.6) |
| V2 success >= SYS2 + 3.0 | +3.0 | -0.8 vs always-ask; the new gate itself +0.4 | FAIL |
| V3 learned stop beats the best fixed budget (ratio < 1, upper < 1) | | give-up vs fixed k=15: T1 0.71 [0.63,0.79], T2 0.38 [0.30,0.47], T3 0.34 [0.29,0.41] | PASS |
| K1 request puts the missing piece in top-20 >= +10 points over random, interval above 0 | +10 | name + neighbour words 32.3% vs random 0.7%: +31.6 [+15.6,+47.7]. Behaviour check 100%. (n = 31) | PASS (small n; limits below) |
| A1 aid ratio r12/r1 of self-assessed <= 0.75 x that of always-ask | 0.75 | 1.35 [0.96,1.72]. Always-ask 0.35, self-assessed 0.47. | FAIL |
| W1 pairwise value model beats twin+vote by +2.0 (interval above 0) and its shuffled control by +3.0 | | vs SYS2 pick -1.5 to +2.0. All intervals include 0 except blind logistic T2 +2.0 [0.0,+5.1] (just touching 0). It beats its shuffled control by a lot. | FAIL |

## How it was built
- **Engine.** It is the SYS2 engine, decisions and random numbers unchanged. The first 30 T1 wishes are identical to SYS2. T1 raw is 41.4% success / 14.6% wrong, same as SYS2.
- **Log.** I added a log of the whole process: the state after every question (24 features), the top 20 candidate pieces, and the top 15 behaviour classes with one piece each, each marked right or wrong on the hidden inputs. Policies are replayed on these logs. Stopping early gives the same questions up to that point.
- **Training and test.** Training used experience wishes E only: 5,484 wishes with ONE human-noise seed (SYS2 used two). Test sets were frozen T1 (240), T2 (240), T3 (400), 3 seeds each. Every threshold or policy setting was chosen on E held-out libraries, never on T.
- **Piece history.** How often a piece was delivered right in E wishes of other libraries (leave-library-out).
- **Person.** Simulated, same as SYS2: noise 10%, "don't know" 10%, "don't care" 30% on nasty inputs. No real person.
- **Question count.** Every question asked is counted, including ones answered "don't know". SYS2's own count leaves those out, so my counts are about 1 higher.

## 1. Does it know if its delivery is right? (calibration)
Committed deliveries only (T1 n=403 over 3 seeds, T2 161, T3 281). ECE uses 10 equal-count bins. Cells are ECE / Brier / AUC.
| learner | T1 | T2 | T3 |
|---|---|---|---|
| SYS2 gate (trees, 18 features, refit by me on the same data) | 0.117 / 0.176 / 0.741 | 0.089 / 0.204 / 0.757 | 0.100 / 0.244 / 0.640 |
| trees, 24 features | 0.112 / 0.180 / 0.735 | 0.108 / 0.191 / 0.792 | 0.105 / 0.247 / 0.649 |
| trees, 24 + piece history (best by mean ECE) | 0.103 / 0.176 / 0.748 | 0.081 / 0.197 / 0.776 | 0.117 / 0.245 / 0.655 |
| logistic, 26 features | 0.090 / 0.171 / 0.746 | 0.120 / 0.204 / 0.760 | 0.097 / 0.233 / 0.683 |
| trees 26 + isotonic | 0.105 / 0.175 / 0.742 | 0.093 / 0.201 / 0.768 | 0.121 / 0.249 / 0.640 |
| trees 26 + Platt | 0.092 / 0.173 / 0.748 | 0.111 / 0.204 / 0.776 | 0.114 / 0.244 / 0.655 |
| trees 26 + isotonic, importance-weighted E->T (uses T features, no labels) | 0.114 / 0.176 / 0.741 | 0.085 / 0.201 / 0.760 | 0.144 / 0.254 / 0.639 |
| CONTROL shuffled labels | 0.192 / 0.234 / 0.477 | 0.130 / 0.253 / 0.560 | 0.136 / 0.271 / 0.453 |
| LEAK TEST no name words, no history | 0.127 / 0.187 / 0.723 | 0.081 / 0.195 / 0.784 | 0.111 / 0.244 / 0.660 |
- **Reliability** (trees 26, T1, predicted -> real): 0.24->0.39, 0.45->0.56, 0.64->0.82, 0.79->0.88, 0.94->0.90. On T3 it is too sure: 0.66->0.36, 0.82->0.50.
- **In-distribution check.** On E held-out (same world, never-seen libraries) AUC is 0.70-0.71 and the best ECE is 0.058 (isotonic). So it is not only a shift problem. The features do not carry enough.
- **No learner helps.** SYS2's gate is as good as every learner I tried. More features, history, isotonic, Platt, logistic and a label-free shift correction change nothing.
- **Operating point** (threshold for wrong <= 5% chosen on E; T1 wrong came out 5.4-8.6 because E is harder). Success on T1 / T2 / T3:
  - SYS2 gate: 31.8 / 7.2 / 7.0.
  - Trees 26: 32.2 / 8.5 / 7.5.
  - Shuffled control: 13.5 / 2.9 / 3.3.
  - At matched wrong 5% (retrospective), every learner is 28.9-31.8 on T1.

## 2. Does it know that it has no answer at all? (the good news)
It predicts "a correct piece exists in memory" from the final state. AUC is 0.931 (T1), 0.949 (T2), 0.935 (T3). On E held-out it is 0.917.
| set | wishes not delivered | of these truly unsolvable (need new knowledge) | predicted "fetch" (P < 0.3) | of those truly unsolvable |
|---|---|---|---|---|
| T1 | 60.7% | 81.3% | 72.1% of them | 94.3% |
| T2 | 87.2% | 94.4% | 86.1% | 97.8% |
| T3 | 86.4% | 93.9% | 87.8% | 97.8% |
The three-way decision works: commit; ask the person more (a correct piece probably exists); or fetch knowledge (precision 94-98%). The system is much better at "I do not know this yet" than at "my answer is right".

## 3. Conformal sets: "one of these k pieces" (one piece per behaviour class)
Calibrated on E held-out libraries (408 solvable wishes). Tested on solvable T wishes, where a correct piece exists in memory.
| alpha | method | T1 coverage / mean size | T2 | T3 | E held-out |
|---|---|---|---|---|---|
| 0.10 (target 90%) | top-k classes (k=3) | 96.9 / 3.00 | 97.1 / 3.00 | 96.4 / 3.00 | 91.7 / 3.00 |
| 0.10 | score gap | 94.2 / 1.29 | 93.1 / 1.38 | 92.1 / 1.47 | 91.5 / 4.17 |
| 0.20 | score gap | 94.2 / 1.07 | 93.1 / 1.19 | 90.9 / 1.23 | 86.7 / 1.95 |
| 0.05 | score gap | 96.6 / 3.63 | 98.0 / 4.40 | 99.4 / 4.32 | 95.9 / 8.39 |
- **Coverage by set size** (T1 / T2 / T3 / E):
  - 1 piece: 93.9 / 93.1 / 90.3 / 85.1.
  - 2 pieces: 96.3 / 96.1 / 93.9 / 89.3.
  - 3 pieces: 96.9 / 97.1 / 96.4 / 91.7.
  - 5 pieces: 98.2 / 98.0 / 98.2 / 94.3.
- **Mondrian by confidence** (alpha 0.10): coverage 97.1 / 94.3 / 94.3, mean size 1.65 / 1.72 / 1.85.
- **Limits.**
  - The guarantee covers only wishes where a correct piece exists (T1 45%, T2 14%, T3 14%). The system does not know which those are, though section 2 gives a guess.
  - Coverage on T is above target because E is harder than T. The sets are cautious.
  - The first piece alone is already right in 94% of solvable wishes, so sets add little. The real loss is in unsolvable wishes and false friends.

## 4. Asking: when to stop (value of information)
Always-ask is the SYS2 full flow, about 16 questions. Policies were replayed on the logs. All settings were chosen on E held-out libraries.
The selection rule: fewest questions per success, with wrong not above always-ask's own E-val wrong, and success >= always-ask - 1 point.
Amendment: I changed the wrong rule after seeing that always-ask itself had 5.4% wrong on E-val (isotonic ties). This was before any T number of the policies.
| policy (chosen on E) | T1: success / wrong / questions per wish / questions per success | T2 | T3 |
|---|---|---|---|
| always-ask | 32.6 / 6.7 / 16.2 / 49.7 | 8.9 / 3.9 / 15.6 / 175.8 | 7.9 / 5.7 / 15.8 / 199.1 |
| fixed budget k=15 | 32.2 / 6.7 / 14.4 / 44.7 | 9.3 / 4.7 / 13.8 / 148.3 | 7.7 / 6.6 / 13.9 / 181.6 |
| stop early when p >= 0.85 | identical to always-ask (p never gets that high early) | | |
| LEARNED GIVE-UP (gamma 0.12) | 31.8 / 6.2 / 10.0 / 31.6 | 8.2 / 3.6 / 4.6 / 56.5 | 7.7 / 5.3 / 4.8 / 62.2 |
- **Give-up vs always-ask**, questions per success ratio: T1 0.64 [0.56,0.70], T2 0.32 [0.27,0.38], T3 0.31 [0.27,0.35].
- **Success difference:** -0.8 [-1.6,-0.3], -0.7 [-1.5,-0.1], -0.3 [-0.6,0.0].
- **Wrong difference:** -0.4, -0.3, -0.3.
- **Matched wrong 5% on T1 (retrospective):** always-ask 56.1 questions per success at 29.1% success; give-up 32.0 at 28.5%.
- **What the rule is.** After each question it predicts "will my final delivery be right?". If the chance is below gamma, it stops asking and says "I do not know this yet". It never commits early. The saving comes from not asking about wishes that memory cannot solve.
- **What did NOT work: the early-commit value-of-information planner.** It was fitted backward on the logs, with 15 settings of wrong-commit cost and question cost.
  - On E held-out no setting reaches wrong <= 5% without losing more than 1 point of success. Best: wrong 4.7, success 9.6 vs 13.1.
  - On T1 at lambda 0.8 it gives 34.3 success but 12.4 wrong.
  - Cause: stopping when the estimate happens to be high inflates wrong commits (optional stopping).
  - My first lambda grid (6-30) was wrong, because the E-val commit threshold is 0.48. I changed it before seeing any T number of the planner.
  - The give-up rule was added after the planner failed on E. It is not a pre-planned family.
- **Which question to ask** (max-disagreement vs battery vs learned) was NOT re-tested. The engine's own order was used.
- **Wrong rate.** T1 wrong came out 6.2-6.7, not 5.0, for both policies, because the E threshold does not transfer exactly. The comparison is equal-wrong between the two policies, not exactly 5%.

## 5. Knowledge ask (fetch1 pool, 4,845 pieces)
682 of 880 T wishes have no correct piece in memory (77.5%). A correct piece exists in the pool for only 31 of them (T1 6, T2 12, T3 13). Only these 31 can be tested. Cells show the share of the 31 where a correct piece is in the top-k fetched.
| request | top-5 | top-20 | top-50 | top-200 |
|---|---|---|---|---|
| random ask | 0.2 | 0.7 | 1.7 | 6.6 |
| name words only | 25.8 | 29.0 | 29.0 | 48.4 |
| name + words of the 5 nearest known pieces | 25.8 | 32.3 | 38.7 | 61.3 |
| behaviour check (the person's answers so far) | 100 | 100 | 100 | 100 |
| full request | 96.8 | 100 | 100 | 100 |
- **Result.** At top-20, name + neighbours beats random by +31.6 [+15.6,+47.7]. The median place of the first correct piece is 1 for the full request, 671 for name only, and about 2,400 for random.
- **Limits.**
  - n = 31 only.
  - The behaviour check needs the pieces downloaded and run, so it is a verification, not a search. The name request is what steers the download.
  - The pool was built by name-steering. With the random arm only (13 fixable wishes) the name request still gives top-20 46% vs 2.1% random.
  - fetch1 found that steered fetching does NOT raise the final score over random fetching (+0.7 [-1.3,+2.7]).
  - So the request finds the piece when the pool holds it, but the pool holds a fix for only 4.5% of needy wishes.

## 6. Aid curve over 12 rounds (T1, memory 1,400 -> 10,200 outside pieces, 2 seeds)
aid = (human questions + 800 outside pieces released that round) per delivered success. The gate and give-up rule are retrained every round on all experience wishes so far (800 new per round).
| round | memory | always-ask: success / q per success / aid per success / "I do not know" % | self-assessed (give-up): success / q per success / aid per success / IDK % | aid ratio self/always |
|---|---|---|---|---|
| 1 | 1,400 | 11.2 / 139 / 169 / 82 | 6.5 / 40 / 92 / 92 | 0.54 |
| 3 | 3,000 | 15.6 / 102 / 124 / 81 | 15.6 / 52 / 73 / 81 | 0.59 |
| 6 | 5,400 | 25.4 / 64 / 77 / 68 | 25.0 / 32 / 45 / 69 | 0.58 |
| 9 | 7,800 | 28.7 / 57 / 68 / 67 | 26.2 / 27 / 40 / 70 | 0.58 |
| 12 | 10,200 | 33.3 / 49 / 59 / 57 | 33.3 / 33 / 43 / 57 | 0.73 |
All 12 rounds are in out/an4.md.
- **Wrong-commit % per round.**
  - Always-ask: 7.1 5.4 3.1 3.8 5.2 6.2 4.8 4.6 4.8 4.2 5.8 10.2.
  - Self-assessed: 2.1 5.2 3.1 2.7 4.2 6.0 4.6 4.6 4.0 4.0 5.2 10.2.
  - Round 12 is high for both: the threshold learned on E does not transfer there.
- **Aid falls with knowledge for both.** Always-ask goes 169 -> 59, ratio r12/r1 0.35 [0.24,0.47]. Self-assessed goes 92 -> 43, ratio 0.47 [0.28,0.66].
- **A1 fails.** The ratio of ratios is 1.35 [0.96,1.72]; the line needs <= 0.75.
- **Self-assessment is cheaper in every round** (mean aid ratio 0.60). Questions per wish rise from 2.6 to 11 as memory grows.
- **The saving shrinks with memory** (0.54 -> 0.73), because fewer wishes are hopeless. It lowers the starting point and does not bend the curve.
- **Cost in success:** -1.1 points per round on average. Worst: -4.8 in round 1, -2.5 in round 9.
- **Shape.**
  - Always-ask fits log-linear best: -58 per e-fold, SSE 378. Power law N^-0.58 has SSE 524; exponential in N has SSE 994.
  - Self-assessed fits a power law N^-0.44 best: SSE 159 vs 234 for log-linear.
  - Neither is exponential. Success itself grows 11 -> 33%.
- **Ignore the "fixed budget" arm in out/an4.md.** The budget picked on 120-240 E-val wishes jumps between 0 and 11, and wrong reaches 8-13%.

## 7. Which is more positive (pairwise value model on verified outcomes)
This is among wishes whose top-20 candidate list holds a correct piece. Cells are right-rate on T1 / T2 / T3.
| picker | T1 | T2 | T3 |
|---|---|---|---|
| SYS2 pick (twin + vote + self vote) | 94.8 | 93.1 | 90.3 |
| top score, first | 94.4 | 93.1 | 90.3 |
| shortest of all 20 | 27.8 | 16.7 | 24.2 |
| pairwise logistic | 93.2 | 92.2 | 90.3 |
| pairwise boosted trees | 93.5 | 94.1 | 89.7 |
| blind pairwise logistic (no engine pick / rank) | 94.4 | 95.1 | 90.9 |
| shuffled control, trees | 28 | 35 | 23 |
- **Differences to SYS2's pick:** -1.5 to +2.0. All intervals include 0 except blind logistic T2 (+2.0 [0.0,+5.1]) and blind trees T1 (-1.2 [-2.5,-0.3]).
- **Verdict.** The learned comparison is real (far above its shuffled control) but adds nothing over what the engine already picks. Picking among candidates is not the bottleneck. The bottleneck is whether a right piece exists and whether to trust it.
- **Not done.** Pairwise value for questions and for fetch targets was not trained. Questions use the engine order; fetch targets use the hand-made request only.

## What this says for the goal (plain)
1. **Does it know what it knows?** Half.
   - It knows when it has no answer (AUC 0.93-0.95). That is enough to stop wasting human questions: 36% fewer per success on T1, about 68% fewer on T2/T3, for about 1 point of success.
   - It does not know if its answer is right (AUC ~0.75). SYS2's gate was already as good as every trick tried.
2. **Aid falls only as memory grows** (log-linear to power law). Self-assessment lowers the whole curve (about -40% aid on average) but does not bend it. Help falls because knowledge grows, not because the judgement improves.
3. **What would move it.** Features that separate false friends. The same 24 features give AUC 0.7 even inside E; more learners do not help. The conformal set and the three-way decision (commit / ask / fetch) are ready to use as they are.

## Honest list of changes and limits
- **Training data.** E has one noise seed. The second seed was stopped to free CPU for the rounds, after a stray duplicate background job was found and killed. SYS2's gate was refit by me on this data as the reference (T1 31.8 here vs 29.4-31.0 reported by SYS2).
- **Rounds.** 800 experience wishes per round (not 1,500; time) and T1 only (2 seeds). Round-12 wrong of 10% shows the threshold drifts.
- **Setting.** Simulated person only. Memory and battery as in SYS2.
- **Amendments** (listed in section 4): the lambda grid, the give-up rule, and the wrong rule. T was never used to select anything.
- **Not done.** Learned question choice, learned fetch-target value, a real person, and fetch-driven rounds (fetching only on "I do not know" instead of 800 blanket pieces per round, which needs real fetches).
- **Crashes.** Two memory crashes, and a duplicate background job, cost time. No result was taken from a crashed or half-finished run.

Files: fork_az/guided/br2/ (system/engine2.py log engine, system/run3.py runner, common.py, voi.py, an1.py to an5.py, out/an*.md, out/runs/*.pkl about 130 MB, PASS_LINES.md). MASTER.md section 6 was appended. system2, fetch1 and all other protected folders were not changed.

