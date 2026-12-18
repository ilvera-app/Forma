# R10 PASS_LINES. Written BEFORE the runs. Never changed after.

Question: does "RESTART" (every sampling round of the leftover-concept search takes a FRESH random set of 6 visible rows, 5x rounds, no training; bt1 mode ctlRacc) beat the BASELINE (same loop, no extra step) on big test sets?
Both arms: best net f1/runs/big_kl1_aug.pt, no-pool learned-only stack (bt1 go.sh/full.sh) + e155 pieces (ALPHAPOOL, XDL, XBAN). Same projects, same code, only BT_MODE differs. Order after the hard sweep: XDL first, then restart on what is still open.
Sets: layer (held layer projects: the largest every-k-th subset that fits the time, same for both arms; all 58 only if time allows), long30, long100 (same project lists as E149 where they fit).
NOISE = the root-count difference of two runs of the SAME arm (restart) with different BT_SEED on the same layer subset (floor 2 roots).

PASS (all needed):
 P1  layer subset: restart right minus baseline right > 2 x NOISE and at least +5 roots.
 P2  WRONG = 0 in every run of every arm, on every set.
 P3  long30 and long100: restart right >= baseline right (no loss), and at least one of them above by > 2 x NOISE scaled by root count (NOISE x set roots / layer subset roots, floor 2).
Verdict "restart is the new default": P1+P2+P3. If P1+P2 pass but P3 does not: "wins on layer only". Otherwise: not shown, baseline stays. Failure is reported as failure.
Numbers are given per set with root counts of the subsets actually run.
