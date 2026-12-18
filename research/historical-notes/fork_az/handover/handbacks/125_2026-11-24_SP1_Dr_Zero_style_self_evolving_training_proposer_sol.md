time: 2026-11-24T19:09:26.096Z
source: agent-a3897d9c06b3acc0c.jsonl
(helper output, saved verbatim; not owner text)

# SP1: Dr. Zero style self-evolving training (proposer + solver + GRPO/HRPO) (2026-11-24)
(Written by a helper agent. Code and results are in C:\Users\ilver\Desktop\AI\model\sp1\. Main session: please save this as model/sp1/REPORT.md. PASS_LINES.md was written before the final runs and never changed.)

## Summary
1. RESULT: NEGATIVE. The solver did NOT get better. P1 FAIL, P2 FAIL. Pass lines P3, P5, P6 FAIL. Only P4 and P7 PASS.
2. Built: solver = copy of net_B (m16c). Proposer = learned distribution over task shapes (size bucket x top-op group x source mut|lib, plus sampling temperature), updated by the edge reward (1 when exactly 1 of 8 samples is right, 0 when 0 or 8). Reward = exact checker (fits all rows AND equals the hidden program on 150 fresh inputs aimed at its constants, bonus if shorter, -0.3 if it fits but is wrong).
3. Solver update = policy gradient with group-relative advantages (GRPO, one group per task, n=8) or structure groups (HRPO, size bucket x top-op), plus replay of 8,000 original train items. 5 rounds x 12 iterations x about 100-128 new tasks x 8 samples (about 6,000 tasks per run).
4. Start net on the fixed 600 held-out items: 51.3% correct (size 8-12: 47.0%; 13-20: 26.5%). Replay-only control after 5 rounds: 53.7% (it also drifts up about +2).
5. After 3 rounds: GRPO 47.7%, HRPO 50.2%, control 52.0%. On size 8-12: GRPO 40.5, HRPO 45.5, control 47.5, start 47.0. GRPO is worse than the control by 26 net items of 600 (25 vs 51 items won each way). After 5 rounds: GRPO 47.7, HRPO 48.8 (control 53.7).
6. WHY (seen in the task logs): the proposer learned to make TINY tasks (mean size 7.8 -> 4.8; field picks like get:R{...}.y, cat(x,"-")). Edge share went 29% -> 39-48%, but these edge tasks are mostly spec ambiguity (the solver sees only 4-12 of 60 rows and picks the wrong field or constant 1 time in 8). Training on them pushes the solver to small guesses and hurts size 8-12. The proposer also moved to the lowest temperature (0.8: 90% mass).
7. Extra tries (after the fixed runs, labelled exploratory, not scored): size-bucket quotas for the proposer + 12 visible rows (grpo_strat12) stops the harm (49.7-52.5%) but gives no gain; same with 14 rounds: 49.7% vs replay-only 52.3% (27 vs 43 items won each way). A 5x higher learning rate is worse (44.3% at round 5).
8. Accepted-wrong answers (fits all rows, wrong on fresh inputs): start 1.5% of items (2.8% of accepted). Variants stay 1.0-2.0% of items (2.0-3.9% of accepted). No clear change, but P3 fails as written (last-round share 3.4-3.6% vs limit 3.3%).
9. Real concepts (25 non-constant, 18 no-twin; E81 protocol, tables only): start 8/25, control 4-6/25, RL runs 3/25. This test is NOT readable: neighbouring nets swing between 3 and 21 of 25 (grpo_hi r4: 21/25 while its synthetic score fell). Do not use it for or against.
10. Limits: one seed per run; 600 items give sd about 2 points; proposer tasks come from the same net's own samples and from only 48 library concepts (lib share 5-10%, mostly toy record shapes).

## Setup in plain words
- Task = hidden program + table. The proposer takes a train item's spec, samples programs from the net (a new variant, never one of the 1,400 eval programs; 8-22% of tasks equal a train-set program, counted), computes a fresh aimed table with the TS evaluator (edge values + the program's own constants, up to 60 rows, programs that throw or are constant are dropped). Library arm: one of the 48 library templates with holes filled by variables or small decoder-made parts.
- The solver sees 4-12 random rows (the training distribution), samples 8 programs at temperature 1, no counterexample loop in training (the loop is used in evaluation).
- Update: weighted cross-entropy (weight = advantage), Adam lr 1e-4, 4 minibatch steps per iteration, plus replay cross-entropy weight 0.5. Control = same steps and lr, replay only.
- Evaluation = m16b protocol (K=96, 4 rounds, tables only) on a fixed 600 (100 size<=4, 100 size 5-7, 200 size 8-12, 200 size 13-20), same visible rows and random streams for every net.

## Per-round table: fixed held-out 600 (correct %, one run each)
| run | all 600 | <=4 | 5-7 | 8-12 | 13-20 | loops | accepted-wrong % of items | % of accepted |
|---|---|---|---|---|---|---|---|---|
| START | 51.3 | 91.0 | 70.0 | 47.0 | 26.5 | 48.6 | 1.5 | 2.8 |
| ctrl r1 | 53.5 | 94.0 | 72.0 | 48.5 | 29.0 | 49.7 | 1.5 | 2.7 |
| ctrl r2 | 52.3 | 91.0 | 68.0 | 51.0 | 26.5 | 50.3 | 2.0 | 3.7 |
| ctrl r3 | 52.0 | 93.0 | 66.0 | 47.5 | 29.0 | 50.9 | 2.0 | 3.7 |
| ctrl r4 | 53.3 | 91.0 | 70.0 | 48.0 | 31.5 | 51.4 | 1.5 | 2.7 |
| ctrl r5 | 53.7 | 95.0 | 73.0 | 49.5 | 27.5 | 50.3 | 1.8 | 3.3 |
| GRPO r1 | 52.3 | 91.0 | 68.0 | 47.5 | 30.0 | 49.7 | 1.5 | 2.8 |
| GRPO r2 | 49.8 | 89.0 | 65.0 | 46.0 | 26.5 | 49.1 | 2.0 | 3.9 |
| GRPO r3 | 47.7 | 88.0 | 67.0 | 40.5 | 25.0 | 45.7 | 1.5 | 3.1 |
| GRPO r4 | 49.3 | 87.0 | 72.0 | 41.0 | 27.5 | 46.2 | 1.0 | 2.0 |
| GRPO r5 | 47.7 | 89.0 | 62.0 | 43.0 | 24.5 | 45.1 | 1.7 | 3.4 |
| HRPO r1 | 52.8 | 92.0 | 73.0 | 50.0 | 26.0 | 49.7 | 1.3 | 2.5 |
| HRPO r2 | 51.3 | 92.0 | 66.0 | 47.0 | 28.0 | 46.8 | 1.7 | 3.1 |
| HRPO r3 | 50.2 | 88.0 | 68.0 | 45.5 | 27.0 | 43.9 | 1.2 | 2.3 |
| HRPO r4 | 49.5 | 91.0 | 66.0 | 43.0 | 27.0 | 46.2 | 1.2 | 2.3 |
| HRPO r5 | 48.8 | 92.0 | 63.0 | 41.0 | 28.0 | 46.2 | 1.8 | 3.6 |

Paired items (only one net right): GRPO r3 vs start 22 / 44; GRPO r3 vs ctrl r3 25 / 51; HRPO r3 vs start 28 / 35; HRPO r3 vs ctrl r3 26 / 37; ctrl r3 vs start 35 / 31; GRPO r5 vs ctrl r5 16 / 52; HRPO r5 vs ctrl r5 20 / 49.

## Exploratory runs (after the fixed lines; not scored)
| run | all 600 r1..r5 | 8-12 r1..r5 |
|---|---|---|
| ctrl_hi (replay only, lr 5e-4) | 52.3 52.5 51.3 52.0 51.0 | 51.0 51.0 47.0 49.0 42.5 |
| grpo_hi (lr 5e-4) | 47.7 48.3 46.8 46.7 44.3 | 40.0 46.0 43.5 42.0 37.0 |
| grpo_strat (bucket quotas, random 4-12 rows) | 50.5 49.0 49.7 50.0 49.3 | 44.0 45.0 44.0 46.0 44.5 |
| grpo_strat12 (quotas + 12 visible rows) | 51.3 52.5 51.3 50.7 49.7 | 47.5 47.5 46.5 47.0 48.0 |
| long_strat12, 14 rounds | 49.7 at r14 (8-12: 44.0, 13-20: 27.0) | |
| long_ctrl, 14 rounds | 52.3 at r14 (8-12: 49.0, 13-20: 28.5) | |

## Pass lines (from PASS_LINES.md, scored as written)
- P1 size 8-12 >= start+5 and >= control+5 at round 3: FAIL (GRPO 40.5, HRPO 45.5; start 47.0; control 47.5).
- P2 all 600 >= start+3 and >= control+3 at round 3: FAIL (GRPO 47.7, HRPO 50.2; start 51.3; control 52.0).
- P3 accepted-wrong share <= start+0.5 at round 3 and last round: FAIL for both (GRPO 3.05 / 3.38, HRPO 2.27 / 3.62, start 2.84; limit 3.34).
- P4 proposer edge share last round >= first + 5 (GRPO): PASS (28.8% -> 39.1%). Note: it got there by making smaller, more ambiguous tasks (see item 6).
- P5 real right >= start+3 and > control at round 3: FAIL (3 vs start 8, control 4). Metric unreliable (item 9).
- P6 no collapse (last round >= start-1): FAIL for GRPO (47.7) and HRPO (48.8).
- P7 HRPO round 3 >= GRPO round 3 - 2: PASS (50.2 vs 47.7).

## Proposer: tasks per round
GRPO: tasks 1214 / 1308 / 1118 / 1124 / 1083; edge (1-7 of 8 right) 28.8 / 40.4 / 42.3 / 40.1 / 39.1%; none right 68.6 -> 45.9%; all 8 right 2.6 -> 15.1%; mean size 7.8 / 5.8 / 5.1 / 4.8 / 4.8; loops 33.5 -> 12.3%; library tasks 8.6 -> 4.8%; equal to a train program 9.5 -> 17.6%; wrong-sample rate under 0.12%.
HRPO: edge 29.2 / 35.4 / 45.8 / 46.7 / 48.4%; mean size 8.0 -> 4.7; loops 29.5 -> 9.7%.
What it learned to make: last-round class mass: size <=4 record picks and text joins hold about 60% in both runs (GRPO: (<=4, rec) 0.34, (<=4, text) 0.24; HRPO: 0.31 + 0.31); temperature 0.8 got 0.4-0.9 of the mass. With bucket quotas (strat12) it kept size 5-7 loops (0.23-0.28) plus small rec/text and edge share rose only 28 -> 36-37% in 14 rounds.
Also: tasks that were a solver-impossible "0 of 8" fell from about 69% to 46-54%, but mostly because the tasks got easier or smaller, not because the solver got better.
Examples of edge tasks (examples_r*.txt in each run folder): truth cat(IN2,S:-), solver mostly cat(IN2,S:,) (1 of 8 right); truth get:R{name,price,qty}.price(IN4), solver picks .qty or IN3. These are table-ambiguity cases, not hard programs.

## Why no gain (reading, not proven)
- The edge reward cannot tell "hard" from "ambiguous with the 4-12 rows shown". The proposer found the ambiguous small tasks (cheap, plentiful).
- Tasks come from the solver's own samples, so the solver already knows them (8-22% equal to training programs). Same pattern as E80/E86: its own correct outputs add little new.
- With quotas and 12 rows shown the harm goes away, so the harm came from the task mix, but there was still no gain in 14 rounds. Not tested: a proposer that composes genuinely new hard programs (the lib arm gave only 5-10% of tasks and mostly toy records), more rollouts per task, CEGIS inside training rollouts, a bigger replay-free change.

## Limits
- One seed per variant; 600 items (sd about 2 points); no confidence intervals computed except paired counts above. The control itself rises about 1-2 points.
- Real-concept test (25 items) is too noisy to read.
- Library concepts used: 48 templates, holes filled with variables or small decoder parts; only 5-10% of tasks; no proof of "new" beyond: not an eval program, 8-22% equal a train program (counted).
- No GPU rented, no other machines touched. Other helpers' processes shared the CPU (timings vary). I used 2 python processes at most (each with its own node checker children).
- The first 2-iteration pilot was deleted (out/pilot); its eval (51.8%) matched start.

## Files (model/sp1/)
PASS_LINES.md, sp1lib.py (proposer, task maker, rollouts, advantages, gradients, eval), run_sp1.py (variants: start, ctrl, grpo, hrpo, grpo_strat, grpo_strat12), summ_sp1.py (tables + pass lines), paired.py, mkseed.py, mkkeys.py, gen.py/net.py/train.py/m16lib.py/common.py (copies from m16c; gen.py Sampler got dedupe/greedy0 options), checker.ts (adds an `extra` field for aimed fresh inputs), ts/mkrows.ts (table maker), runA-H.sh. Results: out/<variant>/{log.txt, summary.jsonl, rounds.json, eval_r*.json, real_r*.json, examples_r*.txt, net_r*.npz}; variants: start, ctrl, grpo, hrpo, ctrl_hi, grpo_hi, grpo_strat, grpo_strat12, long_ctrl, long_strat12. out/seed.pkl = 8,000 train items with spec vectors (replay + seeds); out/trainkeys.json.

## Re-run
From model/sp1 with OMP/OPENBLAS/MKL_NUM_THREADS=2 and Python 3.12 + Node (NODE_PATH = tsmeasure/tools/node_modules; mkseed.py/mkkeys.py need ../m16c/out/train_AB.pkl):
python mkseed.py; python mkkeys.py; python run_sp1.py start out/start; python run_sp1.py grpo out/grpo 5 12 128 1e-4 1; python run_sp1.py hrpo out/hrpo 5 12 128 1e-4 1; python run_sp1.py ctrl out/ctrl 5 12 128 1e-4 1; python summ_sp1.py; python paired.py. About 25-35 min per RL variant on 2 threads; evaluation 2-4 min per round.

