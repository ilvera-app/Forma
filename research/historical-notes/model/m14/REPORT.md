# M14: the whole-project zoom model with a REAL checker (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/final/summary.txt: matches.)

## Summary
1. The loop never sees the hidden graph: only signatures, tables asked of the old functions (80 rows), and what it kept. Cuts kept only if generated child tables COMPOSE exactly; leaves only if a realisation matches; statements only if they hold.
2. Root functions built AND judged right: 50.6% (long100) to 66.9% across all project sizes (layer 64.7%, long30 57.6%, unions of up to 1,005 concepts 61-67%).
3. The simulated (oracle) checker gave 85-89%: the oracle helped by ~25-34 points.
4. Rounds still grow slowly with size (3 -> 7 from 34 to 1,005 concepts); pass line P2 failed narrowly on 3 of 4 lines.
5. WRONG: 14 of 5,140 roots (0.27%): pass line P1 FAILED. Causes (examples read): rows too narrow for string lengths (slice(s,3,10) vs slice(s,3,len s)) and subnormal floats ((x*0.25)/0.5 vs x/2 at 1e-323). The loop's own check lacks the edge1 aimed questions.
6. Wrong-behaviour control: 0 of 624 tries kept; re-judge with another seed: 0 differences.
7. Not built because of open binder concepts (let/map/filter/fold cannot be cut) or a callee not built.
8. Cost: ~0.5 s checker time per concept; the model is < 2% of the time.

## Files (model/m14/)
PASS_LINES.md, ts/srv.ts (real checker), client.py, diff14.py, run14.py, summ14.py, out/final/ (summary.txt, *.jsonl).
