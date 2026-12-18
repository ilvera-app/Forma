# cut1 pass lines (written BEFORE the final runs; never changed)
Setup: same builder as propose1 (PROP=both), model W2D3, 20 s per round and 1500 checks per round (shared by all boxes of one program), edge questions ON (EDGEV=2). Sets: big 40 (sizes 26-40), fresh 41-60 (first 40 of propose1's fresh set), hidden 60. Noise about +-3 programs on 40.
Development so far (10 big programs, 2 smoke runs): C0 4/10, C1 RS=6 4/10, C2 smoke (T=10: no cut at all because the size head says 7.6 for a 28-node wish; T=4 cuts). T=4 chosen for that reason, not tuned further.
C1 oracle cut (ceiling, measurement only): 
  P1  C1 big 40 built (right) >= 60% for at least one region size (4, 6 or 10).
  P2  C1 WRONG = 0.
C2 learned cut (wish-only):
  P3  C2 big 40 built >= 2 x C0 (mean of 2 runs each), and in BOTH C2 runs.
  P4  C2 WRONG = 0 in every run.
  P5  Curve: C2 built % at 41-60 divided by C2 built % at 3-11 is larger than the same ratio for C0 (flatter), using right counts per bucket 3-11 (hidden), 12-25 (hidden), 26-40, 41-60.
  P6  C2 hidden 60 built not lower than C0 by more than 3 programs.
Words: PASS only if met as written; otherwise FAIL. No "partly".
