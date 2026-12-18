# SP2 PASS_LINES. Written BEFORE any self-play run and before the pretrained net was scored. Never changed after.

## What is run
Nets (all start from net_B, tables only, 8-sort vocabulary):
- P0 = net_B untouched. PT = broad pretrain (1500 steps, mix: syn 50% / composed 32% / rescue-pairs 10% / library 5% / real 1%; rescue pairs from the 46 train layer projects only, NOT the 12 held-out layer projects; real = train-repo concepts that net_B solved, RFT).
- CTRL = PT + replay of the same mix only, same number of gradient steps as the self-play runs.
- SP2 = PT + NEW self-play: proposer COMPOSES tasks from blocks (train / library / rescue / real programs; a typed input leaf is replaced by a whole block), novelty filter (canonical program not equal to any of the 90,000 train items, eval items, rescue/real/library items), UNAMBIGUITY gate (solver samples at 2 temperatures + single-token neighbours of the hidden program; any candidate that fits the visible rows but is not the program = witness -> add the table rows that refute it, extend the table once, else drop; max 14 visible rows), proposer reward = edge (1..7 of 8 right) x size bonus ONLY on gated tasks (0 for dropped tasks), solver = GRPO with HRPO structure groups + broad-mix replay (weight 0.5).
- SP1S = PT + SP1 recipe unchanged (tasks from the solver's own samples, no gate, GRPO, same edge reward) with the same broad-mix replay.
All of CTRL / SP2 / SP1S: same lr, same rounds, same number of gradient steps, same replay, same seeds where possible. Rounds = R (last = final).
Eval: SP1's fixed 600 held-out items (100 size<=4, 100 size 5-7, 200 size 8-12, 200 size 13-20), K=96, 4 rounds, tables only; correct = fits all rows AND equals truth on 150 fresh inputs; accepted-wrong = fits all rows but wrong on fresh inputs. Real non-constant concepts (E81 protocol) reported, not graded.
No-pool loop: E123 config (NOPOOL CUTINV LEAFS=1 LCATCUT DECMAX=200 ORMEMO=1) on the 12 held-out layer projects (STEP=5, 186 roots), each net with its OWN call head refit on that net (same recipe as E120: 20 files x 60 graphs, same epochs). Counted: built, right, WRONG.
Noise: 600 items -> one point = 6 items, sd about 2 points. Loop: decoder luck about +-4 right. One seed each.

## Pass lines (final round = after all rounds)
A1  Pretrain helps: PT correct(600) >= P0 + 2.0 points.
A2  Pretrain safe: PT accepted-wrong share of accepted answers (600) <= P0 + 0.5 points.
S1  New self-play beats replay control on all 600: SP2 final >= CTRL final + 3.0 points.
S2  ... and on size 8-12 (200 items): SP2 final >= CTRL final + 3.0 points.
S3  New self-play beats SP1-style on the same net: SP2 final 600 >= SP1S final 600 + 3.0 points.
S4  No-pool loop not hurt: SP2 loop right >= P0 loop right - 3 AND SP2 loop WRONG = 0 (WRONG must be 0 for every net).
S5  Accepted-wrong not above start: SP2 final accepted-wrong share (600) <= P0 + 0.5 points.
S6  No collapse: SP2 final 600 >= P0 - 1.0 point.
U1  The gate works: wrong-sample share in SP2 training rollouts (fits all rows, wrong on fresh) <= half of the same share in SP1S rollouts, and the share of SP2 tasks that were ambiguous at 6 visible rows is reported.
P4  Proposer learns: SP2 share of edge tasks among gated tasks in the last round >= first round + 5 points.
Words: PASS only if met as written; otherwise FAIL. No "partly". If S1 and S2 fail the new self-play is NEGATIVE, whatever else looks nice. If A1 fails the pretrain is NEGATIVE.
