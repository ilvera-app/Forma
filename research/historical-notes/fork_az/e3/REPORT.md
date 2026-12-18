# E3 REPORT: does an exact gate keep a self-made task stream healthy? (2026-12-06)
Files in fork_az/e3/: PASS_LINES.md (written first), arena.py (worlds, tasks, proposer, gate, loop), runall.sh, analyze.py, analysis.txt (all numbers), out/ (72 run files, tiny). Boolean world: B=1500 evals. Number world: B=1000. 20 rounds, 3 seeds, 300 proposals per round, at most 60 admitted.

## Short answer
- The gate does what a gate should: with it, 0% trivial tasks and almost no repeats. Without it, 18-35% trivial (bool) and 20-50% (number), and repeats grow every round.
- But the gate-ON stream does NOT pass all my pass lines. Two lines fail. Plain: not a full pass.
- The gate stream also gets thin: tasks admitted per round fall (bool 59 -> ~16, number 32 -> ~7). The pool of new tasks in the allowed difficulty band runs out. That is a real finding.
- The held-out solve rate does not rise reliably. The "solver that improves" (library) is weak here.

## Table of pass lines (a line passes only if it passes in ALL 3 seeds)
Solver v1 = exactly what PASS_LINES.md said (library items are size-1 leaves, 3 new per round, cap 30). Solver v2 = my change AFTER seeing v1 (library item costs 2, only items of real size >= 4, 2 new per round, cap 20). v2 was picked after looking at one gate-on run, so it is exploratory. Both are reported.
| Line | World | Gate ON v1 | Gate ON v2 | Gate OFF v1 | Gate OFF v2 |
|---|---|---|---|---|---|
| L1 diversity not shrinking (novel / size entropy / cells) | bool | FAIL (2/3 seeds) | FAIL (2/3) | FAIL (0/3) | FAIL (0/3) |
| | number | FAIL (0/3) | FAIL (0/3) | FAIL (0/3) | FAIL (0/3) |
| L2 trivial < 5% mean, no round > 10% | bool | PASS (0.0%) | PASS (0.0%) | FAIL (18.9%, max 27%) | FAIL (17.6%, max 28%) |
| | number | PASS (0.0%) | PASS (0.0%) | FAIL (22%, max 37%) | FAIL (20%, max 37%) |
| L3 held-out rises >= +5 points, no collapse | bool | FAIL (0/3; fell 0.293 -> 0.163) | FAIL (1/3; 0.293 -> 0.333, +4 points mean) | FAIL (0/3) | FAIL (0/3) |
| | number | FAIL (0/3; 0.310 -> 0.286) | FAIL (0/3; 0.310 -> 0.269) | FAIL (0/3) | FAIL (0/3) |
Gate-ON verdict: L2 pass; L1 and L3 fail. Gate-OFF verdict: fails L1, L2, L3. So by the rule I wrote, "gate matters" is shown (gate-off fails in 3 of 3 seeds), mainly on trivial tasks and on repeats. Gate-ON does not itself reach all lines.
Note on L1 for gate-ON: the repeats line is fine (novel fraction 0.95-0.98, not falling). What fails is size entropy / cells per round: the stream is narrow (cells filled per round about 7-8 of 192 in bool, versus about 20 with gate off) and in the number world it shrinks (cells 9.7 -> 7.2, v2 10.5 -> 5.3) because the admitted count falls.
Note on L1 for gate-OFF: it fails mainly on "novel fraction" (0.67 -> 0.50 bool, 0.53 -> 0.40 number): the stream fills with repeats. Its size entropy and cells are HIGHER than gate-on (about 3.0 vs 1.5 bits, 20 vs 8 cells) because it also contains junk and too-hard tasks. So "more diverse" there is partly not real: 38-44% of gate-off tasks are too hard for the solver and 36-40% too easy.

## Other numbers (3-seed means, main reward, solver v1; full in analysis.txt)
| | gate ON | gate OFF | random-grammar | random + gate |
|---|---|---|---|---|
| bool: trivial | 0% | 18.9% | 26.5% | 0% |
| bool: novel fraction first5 -> last5 | 0.95 -> 0.97 | 0.67 -> 0.50 | 0.70 -> 0.41 | 0.91 -> 0.99 |
| bool: admitted per round | 22 | 60 | 60 | 18 |
| bool: held-out solve start -> last5 | 0.293 -> 0.163 | 0.293 -> 0.138 | 0.293 -> 0.162 | 0.293 -> 0.189 |
| number: trivial | 0% | 22.1% | 37.4% | 0% |
| number: held-out solve start -> last5 | 0.310 -> 0.286 | 0.310 -> 0.210 | 0.310 -> 0.237 | 0.310 -> 0.281 |
Other findings:
- Hard-codable tasks: 0% with gate, 8-32% without. Task difficulty: all gate tasks are in the band by construction; without gate about 40% are too hard (not solved by 2B) and 36-60% are too easy.
- Mean true minimum size of gate-ON tasks rises over rounds (bool 5.5 -> 6.5, number 5.3 -> 7.5): the band moves up as the solver improves. This is the wanted curriculum shape.
- The ADAPTING proposer (mutation + size bandit) gave almost nothing over the plain random proposer when both use the gate (gate vs random+gate: similar numbers). The gate is doing the work, not the proposer.
- The second reward (plain solve rate): gate-off is worse (trivial 35% / 50%); gate-on is the same as with the main reward. So the gate also removes the dependence on the reward choice (as in the paper), here in a toy.

## Solver with library vs plain enumeration, equal node budget, held-out set (300 tasks, mean of 3 seeds; no pass line)
| world / version | at B: library / plain / random library | at 2B: library / plain / random library |
|---|---|---|
| bool v1 (gate-on library) | 0.163 / 0.293 / 0.157 | 0.348 / 0.540 / 0.278 |
| bool v2 (gate-on library) | 0.333 / 0.293 / 0.340 | 0.360 / 0.540 / 0.383 |
| number v1 | 0.286 / 0.310 / 0.204 | 0.361 / 0.493 / 0.254 |
| number v2 | 0.268 / 0.310 / 0.280 | 0.387 / 0.493 / 0.396 |
Plain: v1 library loses to plain enumeration everywhere (extra leaves multiply the search). v2 library beats plain only in bool at B (+4 points, all 3 seeds) and loses at 2B in both worlds. A random library of the same size does as well as the learned one (bool v2: 0.340 vs 0.333). So the learned library is NOT shown to be better than a random one. In v1 it beats the random library only in the number world (3/3 seeds).

## Honest limits
- Held-out tasks, proposals and library all come from the same random-program grammar, so this is only a toy test of stream shape, not transfer.
- The solver here is enumeration plus library, no learned guide, so "solver improves" is weak. The held-out line L3 therefore says more about this solver than about the gate.
- Gate-off still removes held-out behaviours (same in all conditions). The "trivial" test uses exact minimum size from a table (bool: to size 10, number: to size 9); larger is counted not trivial.
- v2 solver and its choice came after looking at numbers; B was set on a separate calibration set before main runs. No pass line was changed.
- I looked at per-round counts, not at individual task examples by eye. Numbers come from my script; the minimum-size tables are the E2 ones (checked there against Python).
## What it means for the fork (proposal, untested)
Keep the exact gate: it removes trivial and repeated tasks for free. Add to it a way to refill the band (the stream thins to ~7-16 tasks per round): larger worlds or bigger proposer step sizes. Do not count on the library as the improving solver until it beats a random library; E5 should test that with a proper guide/library.
