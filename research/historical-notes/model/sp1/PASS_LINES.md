# SP1 PASS_LINES. Written BEFORE the final runs. Never changed after.

## What is run
Solver = copy of m16c net_B (tables only). Proposer = learned shape distribution (class = size bucket x top-op group x source mut|lib, plus sampling temperature), updated by REINFORCE on the edge reward (1 when exactly 1 of 8 samples is right, linear down to 0 at 7/8 right, 0 at 0/8 and 8/8). Solver update = policy gradient with group-relative advantages + replay CE (weight 0.5) on 8,000 original train items.
Reward per sample (exact checker): right (fits ALL rows and equals the hidden program on 150 fresh inputs, aimed at the program's own constants) = 1 + up to 0.25 for being shorter than the hidden program; fits all rows but wrong on fresh inputs = -0.3; else 0.
Variants (same lr 1e-4, same number of gradient steps, same replay): GRPO (baseline = the 8 samples of one task), HRPO (baseline = all samples of tasks with the same STRUCTURE = size bucket x top-op group in the same batch), CTRL (replay only, no new tasks). START = net_B untouched.
Rounds: 5 rounds x 12 iterations x 128 tasks x 8 samples. Evaluation after every round.
Fixed held-out set: 600 items from m16c evalitems (100 size<=4, 100 size 5-7, 200 size 8-12, 200 size 13-20; seed 7; same items, same visible rows, same random streams for every net). Protocol = m16b gen.py: K=96, 4 rounds, tables only. Correct = fits all rows AND equals truth on 150 fresh inputs. Accepted-wrong = fits all rows but differs from truth on fresh inputs.
Real concepts (E81 protocol, tables only): non-constant real held-out concepts the vocabulary can express (n printed), fit on even rows, right on untouched odd rows; also the no-twin subset (small).
Noise: with 200 items one point = 2 items; sd about 3 points. With 600 items sd about 2 points. Numbers are one run each (one seed).

## Pass lines (round 3 = after 3 rounds; "start" = START net)
P1  Held-out size 8-12 correct (200 items), GRPO or HRPO at round 3 >= start + 5 points AND >= CTRL at round 3 + 5 points. (Each variant reported; P1 passes only if at least one variant meets both.)
P2  All 600 items correct, same variant, round 3 >= start + 3 points AND >= CTRL round 3 + 3 points.
P3  Accepted-wrong share of accepted answers (all 600), at round 3 and at the last round, <= start's share + 0.5 points, for the variant used in P1/P2. (Wrong answers must not rise.)
P4  The proposer learns: its share of EDGE tasks (1..7 of 8 solved) in the last round >= its share in round 1 + 5 points, in the GRPO run.
P5  Real non-constant concepts: right on untouched rows at round 3, same variant, >= start + 3 items AND > CTRL.
P6  No collapse: at the last round, all-600 correct >= start - 1 point, for GRPO and HRPO.
P7  HRPO vs GRPO: HRPO all-600 correct at round 3 >= GRPO round 3 - 2 points (structure baselines are not worse).
Words: PASS only if met as written; otherwise FAIL. No "partly". If P1 and P2 fail, the result is NEGATIVE, whatever else looks nice.
