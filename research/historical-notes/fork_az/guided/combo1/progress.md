# COMBO1 progress (checkpoints, real clock)
- 12:18 start. Read OVERVIEW, PLAY1/SPLIT1/FAST1/BLUR1 reports and PLAY1 code.
- 12:23 cslp.c = FAST1 fslp.c copy + shl/shr/mul ops; built cslp.dll (static).
- 12:24 RATE measured: PLAY1 plain search 73,697 nodes per CPU second (rate.py).
- 12:26 PASS_LINES.md written (before results). 12:28 FL plan amended after an 8-task code smoke test (declared in the file).
- 12:30 smoke of rounds.py on 6 tasks OK. Launched 2 chains (BelowNormal):
  A: R0 s0 -> GOAL s0 -> NONOV s0 -> GSHUF s0 -> RANDLIB s0;  B: R0 s1 -> GOAL s1 -> NONOV s1 -> NOV s0.
- 12:31 round 0 (15k behaviours, same for both seeds: round-0 play has no randomness that matters):
  PLAIN 33, J1 44, J12 45, J1FL 48/49, J1KL 44, ALL 48/49 (s0/s1). 0 bad. Eval 72 s wall for 86 tasks.
- 12:36 v1 GOAL rounds 0-2: ALL 48 49 49 (s0), 49 50 51 (s1). FL is the component that adds (J1FL - J1 = +4 / +8); KL adds 0; J12 adds 0-1.
- 12:40 PASS_LINES addendum v2 (before any v2 run): dreamt parts are TAGGED to their wish; FL2 tries tagged parts first;
  GOAL2 = 3 generations per round building on tagged parts. Controls GSHUF2; NONOV/NOV v1 runs reused (no tags -> same code path).
- 12:38 queued: chain C (after B): GOAL2 s0, GOAL2 s1; chain D (after A): GSHUF2 s0, hard.py (10x budget on hard leftovers).
- 13:02 v1 all done. ALL last round: GOAL 51/48, GSHUF 48, NONOV 48/47, NOV 50 (s0). Flat over rounds (slopes CI include 0 except NOV +0.5).
  RANDLIB control (56k random small programs, no play): ALL 53, J1 50 -> beats every played archive. 0 bad, 0 leak everywhere.
- 13:19 v2 (GOAL2 tags) done: ALL 48 / 50 at last round, flat; GSHUF2 48. Hard leftovers at 10x on R0: only clearrun (FL).
- 13:26 v3 RLIB (random library +15k per round, post hoc): 48 50 53 53 55 55 and 49 52 52 54 54 55; slope CI > 0 both seeds; log fit; CPU per solve rises.
- 13:30 hard leftovers on RLIB library: addovf found (J12 171k); rev, pow, isqrt, min, max, cmp, sdiv2 not. absdu without compare: only with a hand-given borrow piece (4 ops, 0.6 s).
- 13:32 FINAL. REPORT.md write refused for sub-agents; full report in the hand-back. Nothing running.
