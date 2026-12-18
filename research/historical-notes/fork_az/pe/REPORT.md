# PE REPORT: learn building blocks from own successes (2026-12-07)
Files: blkenum.c (engine), pelib.py (judge, block learner, runner), driver.py/lane.py (arms), lat.py, summ.py, res_*.json (raw), PASS_LINES.md (written first), runs/o_* (engine logs).

## What I built (short)
- Engine: search by cost with behaviour dedupe, plus "blocks": small patterns where one sub-result is used twice (x&-x, x^(x>>1) ...). A block costs its inner op count, so using it on a sub-result is real DAG sharing. Levels 0..3 stored, level 4+ only checked. Extra "chain" phase: blocks applied again and again to stored small parts (levels 4..9, capped ~2.6M items), then a final check against leaves.
- Blocks are learned from the engine's own solved programs (24 programs from t2 that pass BOTH shift rules at all widths; no human data). Rounds 1/2/3 use 8/12/16 blocks; newly solved programs are added to the pool.
- Judge: every claimed program, at width 8 all inputs (binary 8-bit all pairs, ternary 6-bit all), plus 16/32/64 random+boundary where the task is width-generic, under saturating AND x86 masked shifts. 6 of t2's "found" programs fail it (abs, sign, ispow2, sdiv2, eq, times7): shift or width artefacts. Same judge removes selnz found at 5 ops (uses "shr 1 x").
- Limits: caps/budgets differ from t2 (U8 and B4 300M candidates, T3 100M, ~2.2-2.6M stored). Level 4 of U8 and B4 is complete; ternary is not. Memory per process stayed about 1 GB; 2 processes.

## Pass lines (written before results) and result
| Line | Needed | Got | Result |
|---|---|---|---|
| PE-a unreachable tasks solved (10 tasks) | N_L >= 2, > N_none, > R mean + 2 sd | N_none = 0. L: round1 = 1 (invgray), round2 = 2 (invgray, parity), round3 = 2. R (3 seeds): round1 = 1,0,0 (mean 0.33 sd 0.47), round2 = 0,0,0. Round 2: 2 > 0 | PASS at round 2 only. Round 1 (1 vs 0.33+0.94) is not a pass |
| PE-a oracle H (human textbook blocks, not a result) | info | 1 (invgray) in this run; an earlier larger-cap trial found invgray, parity, flp2 | info only |
| PE-b early kill after round 2 | L must add over R | L has 2, R has 0 | NOT triggered |
| PE-c learned blocks are nameable | >= 3 | x&-x, x\|-x, x\|(x-1), x^(x-1), x^(x>>1), (x+1)&~x, x\|(x+1), (x^(x>>1))>>1, x^(x>>4) | PASS |
| PE-d better than textbook | cost < textbook + full checks | none. invgray 6 = textbook DAG 6; parity 7 = textbook 7 | NO CLAIM (FAIL as a discovery) |
| PE-e lat cost table | lat-optimal differs from textbook | 25 tasks run. All valid ones tie the textbook. The cheaper ones (iszero, eq, abs, sign) fail the masked-shift judge | NO CLAIM |

## Honest details
- Solved = correct at 8 bit only. All the solved ones are width-specific (shifts 1,2,4 fixed): they do NOT generalise to 16/32/64 (gen = False). Not "just correct" for a general tool.
- Only 2 of 10 tasks fall: invgray, parity. popc, rev, clp2, flp2 (not in this run), absdu, clamp, med3, selnz stay unsolved.
- The control is weak: only 6 random draws total. One random draw (R1 round 1) also solved parity with a odd mul program. Error bars are tiny samples; round 2 had L 2 vs R 0,0,0 but this is 3 seeds, not strong statistics.
- Round 1 learned only x^(x>>1) as a shift block; invgray at cost 8 came first. Shifts by 2 and 4 got learned only from the round-1 solution. That is library growth, but it also shows that the blocks mostly re-cut what the engine already found.
- Idea (1) "full DAG enumeration": NOT done as its own exhaustive search. Sharing is only via blocks and the chain phase. Dedupe is per behaviour.
- Ternary run is incomplete (level 4 partly), absdu/clamp/med3 negative results mean only "not found in this budget".
- Idea (4) exhaustive 16-bit binary: not needed, since no claim reached it.

## Verdict (one line)
Learned blocks from the engine's own solved set break the wall for 2 of 10 hard tasks (invgray, parity, 8 bit only, same cost as textbook) and beat random blocks at round 2, but no new or cheaper algorithm was found.

## 3 best next ideas
1. Make blocks width-generic (shift amount as a slot, n = W/2, W/4 ...) so a solved program works at 16/32/64.
2. Score blocks by usefulness (how many new behaviours they unlock), not by how often they occur; this may reach popcount and clamp.
3. Real DAG enumeration for 3-4 ops with state dedupe, then search for cheaper than textbook on tasks whose best known cost is not tiny.

## What would make me drop this line
If 10 random seeds per round give the same 2 tasks as the learned blocks, or if a width-generic version still finds nothing beyond invgray/parity.
