# EXE2 pass lines (written before any run, 2026-12-11 ~11:52)

## World (fixed depth, fresh behaviours)
- Same 15 list steps as exe1 test B. Same strict checker gate for every arm: 24 probes + 40 random lists + ALL lists of length <= 4 over 0..3.
- 10 rounds. Each round: 16 training tasks + 4 held-out tasks = 20 new tasks.
- Every round has the SAME depth mix: 8 tasks of depth 3 and 8 of depth 4 (train), 2 + 2 (held-out).
- "Depth d" means the generator chain has d steps AND no chain of fewer steps gives the same outputs on the probes (so the depth is real).
- Every task has a new behaviour (fingerprint never seen before in this seed).
- World structure: per seed, 5 hidden 2-step "motifs". A task chain is built from parts: a motif (prob 0.5) or one random step. The solver never sees the motifs or the generator chain. (This gives reusable pieces, like real code; stated as a design choice.)

## Arms (same tasks, same budget 300 checks per task, same step guide = exe1's learned next-step ranker on cheap dense labels, retrained each round)
- Start candidates for archive arms: every distinct (by probe outputs) prefix of every archived solved chain. Top 7 by the arm's order, then the plain input.
- DIST: exe1's order (graded output distance, then length).
- DISTW: exe1 exactly: whole archived chains only (no prefixes), distance order. (For comparison with exe1.)
- LEARN: learned start ranker (logistic). Features: start-vs-target output relations, distance bin, start length, first/last step, how often this start was a good start before. Labels (cheap, hindsight): after each round, for every solved task, each candidate start from the archive (minus the task itself) is positive if its probe outputs equal those of some prefix of the solution chain, else negative. Retrained every round on all labels so far.
- GROW: LEARN + grown moves. After each round, the most-reused length-2 fragment in the archived chains (counted once per chain, not already a move, not equal on probes to one existing step or to no-op) becomes one new step. One check is still one try.
- NOARCH: plain input only.
- Solver for all arms: exe1 run-1 solver (each start, then start+1 step in guide order; then guided deepening up to 3 more steps from each start in order).

## Cheat rules
- Held-out tasks are tested at round start, against the archive and ranker as they were then. Only after that they enter the archive and the label set.
- Ranker labels and grown moves come only from the archive (already-tested tasks). Generator chains are only used to make tasks and for the C check.
- Ranker training and label making run chains on probes; this is NOT counted as tries (same as exe1's cheap labels). Stated as a limit.

## Measures (per arm, per seed)
- T[r] = mean tries per new task in round r (all 20 tasks; unsolved = 300). Also split by depth 3 / 4, and by train / held-out.
- S[r] = solved count in round r (of 20).
- Reuse = solved tasks whose winning start came from the archive.

## PASS (main arm = LEARN; GROW judged the same way)
- P1 compounding: T falls at least 3 rounds in a row (T[r] > T[r+1] > T[r+2] > T[r+3] for some r) AND T[9], T[10] both below T[1]; in >= 2 of 3 seeds.
- P2 solved does not drop: mean S over rounds 8-10 >= mean S over rounds 1-3, in >= 2 of 3 seeds.
- P3: 0 wrong in the C check (all solved programs of all arms, fresh inputs, reference = hidden generator chain).
- PASS = P1 and P2 and P3.

## Extra lines (reported, decided now; not part of PASS)
- E1 real compounding beyond "archive exists": mean T over rounds 8-10 at least 15% below mean T over rounds 2-4, in >= 2/3 seeds. (Round 1 has an empty archive in every arm, so P1 can pass just because the archive is no longer empty.)
- E2 learned beats distance: LEARN mean T over rounds 6-10 below DIST, in >= 2/3 seeds.
- E3 grown moves help at equal budget: GROW mean T over rounds 6-10 below LEARN, in >= 2/3 seeds.
- E4 smoothed curve (2-round moving average) version of P1, for noise.
- Any change after seeing results is marked [POST-HOC].

## Changes after the seed-0 pilot (3 rounds), before the real runs (~11:58)
- Pilot 1 (budget 300, cold guide): 0 of 20 solved in every arm, every round. Nothing can be learned.
- Fix 1: the step guide gets a warm start for every arm: cheap labels from 300 random "dream" chains (length 1-4, uniform steps, no task information, no motifs).
- Pilot 2 (budget 300 + warm start): only 2/20 solved in round 1, curves sit at the 300 cap.
- Fix 2: budget 1500 checks per task for every arm (pilot 3: NOARCH solves ~7/20 per round, depth-3 tasks ~900 tries, depth-4 nearly never).
- Pass lines above are unchanged. The pilot files are res/exB2_pilot_s0.json and are not used in the results.
