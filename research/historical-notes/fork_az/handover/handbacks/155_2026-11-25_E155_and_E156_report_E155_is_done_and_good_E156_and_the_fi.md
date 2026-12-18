time: 2026-11-25T07:16:31.696Z
source: agent-ae2fb486c8febcdc7.jsonl
(helper output, saved verbatim; not owner text)

E155 and E156 report. E155 is done and good. E156 and the final table are not done, because the machine ran low on memory.

New LOG line (written to model/innov/LOG.md):
- E155 (xleaf ban): long100 STEP=2 went from 358 to 360 right of 400 (92/96/95/77), WRONG 0. s416 went from 72 to 77 (baseline 75).

How it works: after a counterexample round, xleaf leaves in roots that fail the own check or come out wrong are banned. They stay open on the retry. The code is in model/innov/e155/ (run14.py, ts/srv5.ts `xban`/`clearxban`), switched on by XBAN=1 in l15x5.sh.

Not finished:
- E156 helper columns (XHELP=1: floor, a+b, a-b, a*b, list sum and head as extra columns in `affExpr`) are written but untested. The layer15 run (tag d15, XBAN + XHELP) had 7 of 15 projects logged in e155/out/d15.jsonl, all WRONG 0, with no total yet. Claude Code killed my waiter task for low memory. I could not tell whether the run itself is still alive, and I killed no processes. I did not restart anything, as the kill notice said not to.
- E157 has not started. That means long30, the third layer set (EXCL=4,5 STEP=3) and the final three-set table. layer15 with XBAN alone was also not run.
- I did not send messages to main for E156 or E157, since no results exist.

Top 3:
1. The ban fix (E155) removes the s416 drop: long100 is 360, up from 358 and 349 before xleaf. WRONG stayed 0 in every run.
2. The ban works as the proposal said: a leaf that fails the own check is dropped back to open, and the retry runs without it.
3. Helper columns are a cheap, untested next step. Run d15 to completion first and check layer15 is at least 253 with WRONG 0, then run long30.

Caveat: the first s416-only try (shard 3/4) picked a different 318-root project, with 63 right and WRONG 0. That is not comparable to the baseline and I discarded it.

Please check memory before restarting the runs.
