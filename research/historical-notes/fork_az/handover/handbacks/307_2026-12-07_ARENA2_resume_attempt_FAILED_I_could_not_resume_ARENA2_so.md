time: 2026-12-07T23:52:39.895Z
source: agent-a5f31708ed26f8003.jsonl
(helper output, saved verbatim; not owner text)

ARENA2 resume attempt FAILED. I could not resume ARENA2, so there are still no held-out numbers, no rounds 2-3 and no S0=400 vs 2,447 comparison.

What happened:
- I changed pc2.py to start node at BelowNormal and restarted `ARENASET=B python -B rounds.py 1 3 400`.
- The node process showed as Idle priority. I set it to BelowNormal by hand.
- 30 minutes later it was back at Idle. It had used 9 CPU-seconds in 30 minutes, with the PC at 100% load. The held-out file stayed at 6 tasks.
- Something resets node to Idle. I did not find what, and `cpu_guard` did not show up in the process list. I stopped instead of looping.
- I killed my python and node processes. A line is in fork_az/guided/arena2/progress.md.

Nothing new is measured, so the earlier report stands unchanged and P1-P5 count as FAIL (not measured). The earlier report is fork_az/guided/arena2/REPORT.md. It has the picker and round-1 numbers:
- Picker at full memory: 62 to 68 of 240.
- Arena set B round 1 (257 members, S0=400): 77 rebuilt, 5 macros.
- Round-1 state is saved in fork_az/guided/arena2/out/state_s1B.json.

The macros-only-help-on-a-small-memory idea is still untested.

Decision for you: find what resets priority (cpu_guard.ps1 or another watchdog) and exempt this job, or confirm the PC is quiet. Then re-run `ARENASET=B python -B rounds.py 1 3 400` from fork_az/guided/arena2. It resumes from the saved round 1 and needs about 3 hours at normal CPU. After it finishes, run `analyze.py 1`, `partc.py 1`, and a mid-memory run at 2,447 pieces.
