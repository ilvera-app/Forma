# COMBO1 pass lines (written 2026-12-10 ~12:45, BEFORE any solve result of COMBO1)
Only calibration done before this: cslp.dll built (FAST1 fslp.c copy + shl/shr/mul ops); RATE measured (rate.py):
PLAY1 plain search = 73,697 nodes per CPU second (rev, pow, rnd99_0, rnd99_5, 200k nodes each, 2.7 s each).

## Setup (fixed now)
- Tasks: PLAY1's 86 held-out tasks (same construction, same order, same proof set, same 200-point scalar judge).
- Budget per task: 200,000 nodes, as PLAY1. Search nodes and hash lookups count 1 each (PLAY1 rule).
  NEW: work that is not node-shaped (C engine cslp, Hamming ranking, kernel scan, pair-table build) is charged
  by its CPU time x 73,697 nodes/s. Library building between rounds (play, kernel table) is not charged per task,
  as in PLAY1 (archive index was free there too); play CPU is reported and counted in "CPU per solve".
- Finders (each returns the cost of its first proof-checked solution):
  - JOIN J1: plain search (PLAY1 cache order); the first 20,000 plain nodes each get 4 residual lookups
    (T xor r, T-r, r-T, T+r) in the archive index; also T = not(a), neg(a). Cost of a plain node n: n + 4*min(n,20k).
  - JOIN J12 (idea 3, two-step): as J1 plus a pair table (a op b, op in xor/add/sub, a,b in the top-60 parts by
    64-point Hamming), the same residuals looked up there too: cost n + 8*min(n,20k) + table cost.
  - FL (idea 1, fast leftover): top-3000 parts by 64-point Hamming; for each part a, cslp straight-line search over
    {x,y,1,W,M,a} (13 ops: and or xor add sub ltu not neg shr1 shl1 shl shr mul) on 40 spec points.
    Order: 1 op for all 3000; 2 ops for the top 400; part PAIRS {x,y,1,W,M,a,b} with 2 ops among the top 12;
    3 ops for the top 4; 2 ops for parts 400-3000. Stops at its budget. Cost = CPU x RATE.
    (Amended 12:28 after an 8-task smoke test of the code, before any full run: was top-400 / pairs top-10.)
  - KL (idea 2, kernel + label): factor test of T against every archive behaviour (unique kernels, per-width,
    lossy ones with >= as many classes as T), most collisions first; for each passing kernel, up to 15 same-kernel
    library functions g (cheapest first): search f with g as the only input (1,500 nodes each). Cost = scan CPU x RATE + nodes.
- Arms (budget shares fixed now): PLAIN (200k); J1 (200k); J12 (200k); J1FL (J1 120k + FL 80k);
  J1KL (J1 160k + KL 40k); ALL (J12 100k + FL 60k + KL 40k).
- Rounds (idea 4/5): round 0 = PLAY1 round-0 novelty play (600k nodes, 15k behaviours), shared by all play modes of a seed.
  Rounds 1..5 (6 rounds total): play with EQUAL CPU per round (30 s), keep <= 15,000 new behaviours, then solve.
  Play modes: GOAL (dreaming: random compositions, half of the operands from parts near an unsolved target; kept by
  goal score vs targets still unsolved by ALL: factor test pass, simple residual, bit agreement; cheap first);
  NONOV (PLAY1 random play); NOV (PLAY1 novelty play); GSHUF (GOAL with each target's values shuffled across points
  inside each width = shuffled-target control). Seeds 0 and 1.
- Controls: leak check (archive never stores a held-out fingerprint: PLAY1 forbid); RANDLIB (archive replaced by
  random programs of equal count) at the last round; GSHUF; PLAIN.

## Lines
- P1 beat PLAY1: ALL (GOAL mode, last round) solves >= 55 of 86 in BOTH seeds (PLAY1 best 49), and ALL - J1 paired
  bootstrap 95% lower bound > 0 in at least one seed.
- P2 ablations: a component "helps" if its arm (J12 / J1FL / J1KL) beats J1 by >= 2 tasks in both seeds (last round).
- P3 rounds rise: GOAL ALL slope over rounds 1..5 with 95% interval > 0 in both seeds AND GOAL - NONOV >= +3 at the
  last round in both seeds AND GOAL - GSHUF >= +3 (seed 0).
- P4 growth form: fit linear/log/exponential of solved vs round (AICc); "faster than linear" only if exponential wins
  AND cumulative CPU per solved task falls. Otherwise FAIL, said plainly.
- P5 aid index: share of solution nodes that are self-found parts (archive atoms) in ALL solutions rises round 1 -> last.
- P6 0 wrong: every claimed solution passes the proof set and the scalar judge (0 judge-bad).
- P7 leak: 0 held-out fingerprints in any archive.
- P8 hard leftovers (rev, pow, isqrt, min, max, cmp, sdiv2, addovf, clearrun; absdu with ltu removed from ops and
  parts): listed one by one with a 10x budget; absdu-without-compare PASS only if found with no ltu anywhere in the program.
By construction (said now): PLAIN is constant; every arm contains plain; GOAL play sees the unsolved test targets
(it is test-time search spread over rounds, with the same play CPU as the controls); a held-out task cannot be
solved by a single stored part (forbidden).

## Addendum v2 (written 12:40, after seeing v1 GOAL rounds 0-2 only: ALL 48-49-49 / 49-50-51; before any v2 run)
v1 dreaming only reaches the solver through the archive index and Hamming ranking. v2 links them (all else unchanged):
- GOAL2 play: each round = 3 generations of 10 s CPU. Every part kept for a target is TAGGED with that target's name
  (a memory "parts dreamt for this wish"). Operands for a target come 50% from its tagged parts (best score first,
  up to 200) + Hamming top-100, so dreams of one generation/round build on the earlier ones.
- FL2 finder: tries the target's tagged parts first (score order), then the v1 Hamming order. Same budget and costs.
- Controls: GSHUF2 = GOAL2 with shuffled targets (tags exist but were dreamt for garbage); NONOV/NOV have no tags,
  so FL2 = FL there and the v1 NONOV/NOV runs serve as the controls unchanged.
- Same lines P1-P7 apply to GOAL2 (tag _v2). v1 results are reported too; no line is moved.

## Addendum v3 (written 13:21, after all v1/v2 results; post hoc follow-up, no pass line moved)
v1 showed the RANDLIB control (56k random small programs, no play) beats every played archive (ALL 53).
v3 asks: does a RANDOM library grow the solve count over rounds? RLIB mode: each round adds 15,000 random programs
(sizes 1-7, same generator as RANDLIB, forbid applies) to the round-0 archive; same solver and arms; 6 rounds, 2 seeds.
Judged by the same P3/P4 rule (slope 95% interval > 0; fit by AICc). This is a control-turned-question, stated as post hoc.
Also: absdu without compare: look for a play part equal to the borrow bit ltu(x,y) with no ltu in its program, then
FL with 3 ops from it (this part is CHOSEN by us = by construction; reported as such).
