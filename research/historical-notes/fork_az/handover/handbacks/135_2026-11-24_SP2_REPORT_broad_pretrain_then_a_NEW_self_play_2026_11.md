time: 2026-11-24T23:30:19.268Z
source: agent-a6bc27542f1ebcc9f.jsonl
(helper output, saved verbatim; not owner text)

# SP2 REPORT: broad pretrain, then a NEW self-play (2026-11-25)

## Summary
1. NEGATIVE. The new self-play did NOT beat the replay control. SP2 final 49.7 vs CTRL 53.0 on the 600 items; size 8-12: 44.5 vs 47.0. Pass lines S1, S2, S3, S6 FAIL.
2. The broad pretrain did NOT help on the 600 items: PT 51.0 vs start 51.3 (needed +2). A1 FAIL. Its accepted-wrong share went up (4.4% vs 2.8% of accepted answers), so A2 FAIL.
3. Good news only on safety: SP2 did NOT collapse. Its task size stayed about 9. SP1-style on the same net again shrank tasks (8.2 to 4.9) and ended at 47.3, the worst run.
4. The gate works as a tool. 20-26% of composed tasks had a rival program fitting the first 6 rows. Those got extra rows (about 700-900 per round) or were dropped (1.4-2.3%). Training rollouts then had almost no wrong-but-fits samples (2 of 36,216).
5. But gated tasks are too hard for this solver. 86-90% were solved 0 of 8, only 9-13% were edge tasks. SP1-style tasks (the solver's own samples) were 26-44% edge. Little learning signal, so no gain. P4 FAIL (edge share 10.2 to 12.8).
6. No-pool loop (12 held-out layer projects, 186 roots, each net with its own refit call head): WRONG = 0 for every net. Right: start 130 (original head) or 124 (refit head), PT 128, CTRL 119, SP2 128. S4 PASS (128 >= 130-3).
7. The loop numbers are within decoder noise (the logs say about +-9 built, and my head refit alone moved the start from 130 to 124). Do not read SP2 > CTRL (+9) as a win.
8. 600-item rounds wobble by about +-2 (CTRL went 50.2 / 53.0 across rounds). One seed each. The SP2-vs-CTRL gap of 3.3 is about 1.5 sd, so "SP2 hurts" is not proven either. What is firm: no gain, and no pass line met for the new self-play.
9. Runtime primitives and SUM-sort were NOT in the pretrain. They need other vocabularies (net_r7 / net17); the 8-sort net cannot write them. Real concepts: only 44 of 2,257 train-repo concepts were solved by net_B (kept as pseudo-labels); the library gave only 118 distinct instances.
10. Verdict on the owner's idea: broad data did not lift this decoder, and self-play on top did not either. Next try should fix task difficulty (get 25-40% edge on gated tasks) before more rounds.

## Pass lines (from PASS_LINES.md, written before the self-play runs and before PT was scored; never changed)
| line | rule | result | verdict |
|---|---|---|---|
| A1 | PT 600 >= start + 2 | 51.0 vs 51.3 | FAIL |
| A2 | PT wrong/accepted <= start + 0.5 | 4.38 vs 2.84 | FAIL |
| S1 | SP2 600 >= CTRL + 3 | 49.7 vs 53.0 | FAIL |
| S2 | SP2 size 8-12 >= CTRL + 3 | 44.5 vs 47.0 | FAIL |
| S3 | SP2 600 >= SP1S + 3 | 49.7 vs 47.3 (+2.4) | FAIL |
| S4 | loop right >= start - 3 and WRONG 0 everywhere | 128 vs 130, WRONG 0 for all | PASS |
| S5 | SP2 wrong/accepted <= start + 0.5 | 2.93 vs 2.84 | PASS |
| S6 | SP2 600 >= start - 1 | 49.7 vs 51.3 | FAIL |
| U1 | SP2 wrong-sample share <= half of SP1S | 0.0055% (2 of 36,216) vs 0.0104% (3 of 28,848) | FAIL by a hair; counts are 2 vs 3, meaningless either way |
| P4 | edge share last >= first + 5 | 10.2 to 12.8 | FAIL |

S5 and S4 pass, but S4 is a "did not hurt" line and S5 is a tiny margin.

## What was built
Start = net_B (tables only). PT = 1,500 supervised steps on a mix (lr 1e-4):
- syn 50% (8,000 train items)
- composed 32% (3,000 novel tasks)
- rescue pairs 10% (724 pairs, from the 46 train layer projects only; the 12 eval projects are excluded)
- library 5% (118 distinct instances)
- real 1% (44 train-repo concepts that net_B solved, used as pseudo-labels)

The "call tasks" part: the call head cannot be trained with net_B's vocabulary. Every net got its own call head refit on that net (E120 recipe, frozen net, 8 epochs, call-node accuracy 31.7-32.6%, same as E120's 32%).

CTRL / SP2 / SP1S all start from PT, with lr 1e-4, 4 rounds x 12 iterations x 4 gradient steps (192 steps), and the same broad-mix replay at weight 0.5.

SP2 proposer:
- Composes by replacing a typed input leaf of a root program with a whole block (train, library, rescue or real program). It does 0 to 3 swaps, shares inputs, mutates literals, and caps size at 14.
- Novelty filter: the canonical program (no variable names) must not equal any of the 76k distinct train items, the eval items, or any rescue/real/library item. 27% of candidates were thrown out for this.
- The class distribution (root source x number of swaps x sub-source) is learned by REINFORCE.
- Reward is the edge reward (1..7 of 8 right) x a size bonus, only on gated tasks. Dropped tasks get 0.

Gate:
- Candidates = solver samples at 2 temperatures (64 each) + about 50 single-token neighbours of the hidden program (other input, other literal, other operator, other field).
- A candidate that fits the visible rows but is not the program is a witness. Then add the table rows that refute it (max 14 visible), or extend the table once, or drop.

Solver update: GRPO with HRPO structure groups + broad replay.

## Per-round tables (600 held-out items, K=96, 4 rounds, tables only)
| run | all600 | <=4 | 5-7 | 8-12 | 13-20 | 8-20 | loops | acc.wrong% | wrong/accepted% | real right |
|---|---|---|---|---|---|---|---|---|---|---|
| start | 51.3 | 91 | 70 | 47.0 | 26.5 | 36.8 | 48.6 | 1.5 | 2.8 | 8/25 |
| PT | 51.0 | 92 | 66 | 48.5 | 25.5 | 37.0 | 47.4 | 2.3 | 4.4 | 3/25 |
| CTRL r1 | 50.8 | 92 | 66 | 46.5 | 27.0 | 36.8 | 48.6 | 1.7 | 3.2 | 3/25 |
| CTRL r2 | 50.8 | 92 | 71 | 47.5 | 23.5 | 35.5 | 46.2 | 1.5 | 2.9 | 3/25 |
| CTRL r3 | 50.2 | 90 | 67 | 44.5 | 27.5 | 36.0 | 48.6 | 2.3 | 4.4 | 3/25 |
| CTRL r4 | 53.0 | 92 | 73 | 47.0 | 29.5 | 38.2 | 52.0 | 1.8 | 3.3 | 3/25 |
| SP2 r1 | 51.2 | 93 | 68 | 44.5 | 28.5 | 36.5 | 48.0 | 1.7 | 3.2 | 3/25 |
| SP2 r2 | 51.7 | 92 | 72 | 47.0 | 26.0 | 36.5 | 49.7 | 1.8 | 3.4 | 3/25 |
| SP2 r3 | 51.8 | 90 | 69 | 49.0 | 27.0 | 38.0 | 52.0 | 1.3 | 2.5 | 3/25 |
| SP2 r4 | 49.7 | 90 | 68 | 44.5 | 25.5 | 35.0 | 46.2 | 1.5 | 2.9 | 3/25 |
| SP1S r1 | 47.7 | 89 | 62 | 43.0 | 24.5 | 33.8 | 44.5 | 2.2 | 4.3 | 3/25 |
| SP1S r2 | 50.3 | 91 | 71 | 45.5 | 24.5 | 35.0 | 45.7 | 1.5 | 2.9 | 4/25 |
| SP1S r3 | 49.5 | 88 | 64 | 48.0 | 24.5 | 36.2 | 48.0 | 1.7 | 3.3 | 5/25 |
| SP1S r4 | 47.3 | 88 | 63 | 43.5 | 23.0 | 33.2 | 43.4 | 2.0 | 4.1 | 3/25 |

The start row reproduces SP1's 51.3 exactly. "Real right" (E81 protocol, non-constant, tables only) fell from 8/25 at start to 3/25 for PT and all later nets. Not graded, but it points the wrong way. The pretrain hurt the real concepts, not helped.

Tasks per round (SP2 and SP1S):
| run | round | proposed | kept | dropped | ambiguous at 6 rows | rows added | edge% | none% | all% | mean size | visible rows |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SP2 | 1 | 1152 | 1126 | 26 | 26.1% | 938 | 10.2 | 89.3 | 0.5 | 8.9 | 6.7 |
| SP2 | 2 | 1152 | 1130 | 22 | 23.8% | 799 | 8.6 | 90.3 | 1.2 | 9.0 | 6.6 |
| SP2 | 3 | 1152 | 1135 | 17 | 21.1% | 721 | 9.6 | 89.8 | 0.6 | 8.8 | 6.6 |
| SP2 | 4 | 1152 | 1136 | 16 | 20.3% | 733 | 12.8 | 86.4 | 0.8 | 8.7 | 6.6 |
| SP1S | 1 | 965 | 965 | 0 | n/a | 0 | 26.5 | 71.5 | 2.0 | 8.2 | n/a |
| SP1S | 2 | 981 | 981 | 0 | n/a | 0 | 35.4 | 60.3 | 4.3 | 6.8 | n/a |
| SP1S | 3 | 918 | 918 | 0 | n/a | 0 | 41.7 | 53.9 | 4.4 | 5.3 | n/a |
| SP1S | 4 | 742 | 742 | 0 | n/a | 0 | 43.8 | 49.6 | 6.6 | 4.9 | n/a |

SP1S edge share rises while its tasks shrink: the same SP1 failure (the proposer learns small, easy-edge tasks). SP2's proposer barely moved: top classes stayed near uniform (0.045-0.065), mostly 0-1 swaps.

No-pool loop (E123 config: NOPOOL CUTINV LEAFS=1 LCATCUT DECMAX=200 ORMEMO, 12 layer projects, 186 roots):
| net | built | right | WRONG |
|---|---|---|---|
| start, original head (E123 head2) | 133 | 130 | 0 |
| start, refit head | 127 | 124 | 0 |
| PT | 131 | 128 | 0 |
| CTRL r4 | 124 | 119 | 0 |
| SP2 r4 | 134 | 128 | 0 |

The start with the original head reproduces E123 exactly (133/130/0). SP1S was not run through the loop (time).

## What the proposer made (examples, from out/sp2/examples_r*.txt)
- Size 11: if(not(eq(IN1,IN1)), REC(1,IN0), REC(3,IN0)). The gate added rows until 9 were visible, so the "always the else branch" reading is the only one fitting. Solver 0/8.
- Size 11: add(1, llen(map(map(IN0,B0), REC(B0, get.b(IN1))))). The solver got 1/8 right, with a shorter program (add(get.a(REC(llen(IN0),"ok")),1)).
- Size 14: LIST1 of a 5-term sum of 4 numbers, from rescue + library blocks. Solver 0/8.
- Size 6: sat(IN0, slen(sat(IN1,3))). Solver 1/8.

Many composed programs have odd dead parts (get of a REC built on the spot, lget on an empty list), because the train "syn" blocks themselves are random programs.

## Limits
- One seed each. 600 items: sd about 2 points.
- The pretrain was one setting only (1,500 steps, lr 1e-4, fixed mix). A longer or stronger pretrain is not tested, and was not allowed to replace PT after seeing the result.
- Runtime primitives and SUM-sort are not in the training mix (vocabulary mismatch). Real concepts: 44 items, all easy; library: 118 items.
- The composed tasks and the gate use the same hidden-program checker as SP1; the gate finds ambiguity only against the candidates it tries (solver samples + single-token neighbours), not all programs.
- The loop comparison has decoder-luck noise of about +-9 built; the head refit moved the start by 6.
- U1's "wrong" is defined on the full table, so it hides visible-row ambiguity; the ambiguity evidence is the 20-26% of tasks with a witness at 6 rows.
- Rescue pairs from train projects could share function shapes with the 12 held-out projects (no twin check done).

## Files (C:\Users\ilver\Desktop\AI\model\sp2\)
- PASS_LINES.md, passcheck.py (grades the lines), summ.py (tables)
- sp2lib.py (composition, gate, proposer, rollouts, mix replay)
- rescue.py, real_rft.py, build_mix.py, pretrain.py
- run_sp2.py (ctrl | sp2 | sp1style), eval600.py, eval_util.py
- copies of the SP1 code and data: sp1lib.py, gen.py, net.py, m16lib.py, common.py, train.py, checker.ts, ts/mkrows.ts, out/
- out/mix.pkl (broad mix), out/real_rft.jsonl, out/net_PT.npz
- out/{start,pt,ctrl,sp2,sp1s}/ (summary.jsonl, rounds.json, examples_r*.txt, net_r*.npz, eval_*.json)
- loop/ (copy of the E123 loop, call-head refit scripts, refit_head.sh, run_loop.sh; loop/out/*.jsonl and head_*.npz)

Folders model/sp1, model/innov, gpu, m16c, data were only read (PYTHONDONTWRITEBYTECODE set).

## Re-run
cd model/sp2; set OMP_NUM_THREADS=2, PYTHONDONTWRITEBYTECODE=1.
1. `python real_rft.py out/net_B.npz out/real_rft.jsonl 2400`
2. `python build_mix.py 2000 3000`
3. `python pretrain.py out/net_PT.npz 1500 1e-4`
4. `python eval600.py out/net_B.npz start out/start`, and the same for PT
5. `python run_sp2.py {ctrl|sp2|sp1style} out/net_PT.npz out/<name> 4 12 96 1e-4`
6. `loop/refit_head.sh <net> <TAG>`, then `loop/run_loop.sh <tag> <net> <head>`
7. `python summ.py; python passcheck.py`
