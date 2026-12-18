# EXE4 pass lines (written before any run, 2026-12-11 ~12:32)

## World (same as exe2/exe3)
- Same 15 list steps, same fixed-depth ladder (depth 3/4, 5 hidden motifs per seed, exe2 make_ladder unchanged).
- 15 rounds x (16 train + 4 held-out), held-out tested first. 3 seeds (0,1,2). Budget 1500 tries per task.
- GATE (all arms, stronger than exe3): exe3 gate + 60 long lists (length 10-60) with values 0..2 and a big first item (5..100)
  + all lists of length <= 6 over 0..2.

## Arms (same tasks, same budget)
- REF: exe3 LSTEP_REF code unchanged (baseline), new gate.
- BACK: REF + backward step / meet in the middle.
  - Backward step: from the target probe outputs only (the spec), list the possible "tails" (last 1 or 2 steps) that can
    give such outputs (rule check on what each step can output, e.g. len/sum give one number, sortA gives ascending lists).
  - A learned tail ranker (logistic) orders the possible tails. Labels = hindsight: the real last 1 and last 2 steps of
    every solved chain are good, other possible tails bad. Warm start on the same random dream chains. Retrained every round.
  - Meet: when a search node is tried, the top 2 tails are also tried on it (node + tail). EVERY such check counts as 1 try.
  - The share of probes that node + tail gets right becomes a feature of the node value (the node was already tried, the
    tail checks were counted), so its children are ranked with it.
- BACKNUM: BACK + number-output features (output vs input length, sum, count of evens/odds, max, first item, position)
  in the forward step ranker features and in the tail ranker.

## PILOT CHANGE (seed 0, 3 rounds, before the main run, ~12:33)
- Pilot of the design above (try top 2 tails on every tried node, counted): much WORSE than REF (round 1 solved 5/20 vs
  10/20, mean 1144 vs 847 tries), because each node costs 3 tries.
- Changed to (this is the design that runs): the top 3 two-step tails from the tail ranker are added as one extra "macro"
  child of every tried node, ranked by the tail score, in the same best-first queue. A macro child is a try only when it is
  popped (counted like any node). One-step tails are already normal children.
- Tail hit share is NOT used as a node feature (it would use outputs of a node+tail that was never tried).
- Pilot numbers seen: BACK seed 0 rounds 1-3 mean 708/511/371 vs REF 847/500/483. Seed 0 is in the main run (pilot seen).

## Main measures (per arm, per seed), rounds 2-4 vs rounds 11-15
- U = share of tasks unsolved.
- M = median tries over ALL tasks (unsolved counts as 1500).

## PASS (per arm)
- Seed passes if U(11-15) <= 2/3 x U(2-4) AND M(11-15) <= 0.75 x M(2-4).
- Arm PASS = at least 2 of 3 seeds pass AND 0 wrong in the C check (all solved programs of all arms, 3000+ fresh inputs,
  reference = hidden generator chain).
- Main claim is about BACK or BACKNUM. REF is judged by the same line (expected FAIL as in exe3).

## Extra lines (reported, not PASS)
- X1: per seed, BACK/BACKNUM vs REF: U and M over rounds 2-15 (level gain, not compounding).
- X2: mean tries curve; round-15 values (exe3 saw a jump in round 15).
- Any change after seeing results is marked [POST-HOC].

## Cheat rules
- Backward step and tail ranker use only the target probe outputs and the probe inputs (the spec) plus labels from already
  solved (archived) chains. No hidden generator chain, no TT outputs except the final gate check of a full match.
- Held-out tasks tested first; audit counts as in exe3.
- A node's own outputs are used only after it is tried (counted). Tail checks are counted as tries.
- Not counted (same as exe3, all arms): making labels, training, scoring, running archived starts on probes.
