# EXE3 pass lines (written before any run, 2026-12-11 ~12:20)

## World (same as exe2)
- Same 15 list steps, same fixed-depth ladder with 5 hidden 2-step motifs per seed (exe2 make_ladder, unchanged).
- 15 rounds. Each round: 16 training + 4 held-out tasks (8+2 depth 3, 8+2 depth 4). Held-out tested first.
- Budget: 1500 checks per task, every arm. Unsolved task counts as 1500.
- GATE FIX (all arms): strict check = 24 probes + 40 random lists + all lists of length <= 4 over 0..3 + 30 NEW long random lists (length 10-60, values up to 2/10/100).

## Arms (same tasks, same budget)
- LEARN: exe2 LEARN code unchanged (learned start ranker; exe1/exe2 step guide on distance labels; start-then-steps DFS solver).
- LSTEP: learned step order + joint ranking.
  - Step ranker: logistic, features = step x (output relations, distance bin, previous step, previous 2 steps).
  - Labels (hindsight, dense, cheap): every prefix of every solved chain; each of the steps is run once on the probes; label 1 if it gives the same probe outputs as the solution's next prefix. Also 300 random "dream" chains as warm start (no task info). Retrained every round on all labels so far.
  - Node value ranker (same as exe2 start ranker, plus a feature: share of probes already exactly right). Labels: exe2 start labels + every prefix of every solved chain (good) + prefix plus a wrong step (bad, up to 3 per prefix).
  - Solver: best-first over (start, steps) pairs. Priority = log value(start) + sum of log step scores. Up to 4 steps added to a start. Every popped node is one try (dedup by chain as in exe2).
- LSTEP_REF: LSTEP + one refine. After 1/3 of the budget fails, every waiting node is rescored with the node value of its parent (which was already tried, so its failing outputs are known and used as features) + its step score; new nodes use the same rule.
- LSTEP_REP: LSTEP + grown moves that replace branches. One grown move per round (exe2 rule: most reused 2-step piece in the archive). At each node only the top 6 plain steps + all grown moves are expanded (not all 15 + moves).

## Measures
- T[r] = mean tries per new task in round r (20 tasks). S[r] = solved in round r. Reuse = solved from an archived start.
- Per-round curves for every arm and seed.

## PASS (judged per arm; main claim = any of the 3 new arms)
- Q1: mean T over rounds 11-15 at least 25% below mean T over rounds 2-4.
- Q2: solved does not drop: mean S over rounds 11-15 >= mean S over rounds 2-4.
- Seed passes if Q1 and Q2. Arm PASS = >= 2 of 3 seeds pass AND 0 wrong in the C check (all solved programs of all arms, 3000+ fresh inputs, reference = hidden generator chain).
- LEARN is judged by the same line (baseline; expected FAIL as in exe2).

## Extra lines (reported, not PASS)
- X1: new arm mean T rounds 6-15 below LEARN, per seed.
- X2: slope of T over rounds 2-15.
- Any change after seeing results is marked [POST-HOC].

## Cheat rules
- Held-out tasks tested at round start, before they enter the archive or any labels. Audit counts as in exe2.
- Rankers see the target probe outputs (the spec) and already-tried outputs only. A child node's own outputs are NOT used to rank it before it is tried.
- Labels, ranker training and scoring run chains on probes; not counted as tries (same as exe1/exe2, same for every arm). Stated as a limit.
