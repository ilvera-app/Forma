# BT1 PASS_LINES. Written BEFORE the final runs. Never changed after.

Base net: f1/runs/big_kl1_aug.pt. Loop: no-pool stack, 12 held layer projects (f1/loopc recipe, copy in bt1/loopc). Baseline: 164 of 186 roots right, WRONG 0.
"Open concept" = a concept node still open after the loop's normal hard sweep (HK 600, HR 10) with the base net.

(A) TEST-TIME TRAINING (TTT)
 Same sampling budget for both arms (R rounds x K samples, same counterexample feedback). Control = identical code with 0 training steps.
 PASS A needs ALL of:
  A1  TTT solves >= 30% of the open concepts (concept accepted by the checker on all table rows);
  A2  TTT solves >= 2x as many open concepts as the control (if control = 0: TTT >= 3);
  A3  the loop re-run with TTT results accepted: WRONG = 0 and right >= 164.
 Time cost is reported, not a pass line.

(B) EXECUTION / SEMANTICS AUXILIARY TRAINING (aux: from program + spec without output block, predict the output block of the spec; same recipe as big_kl1_aug: scratch, H768, 6000 steps, B96, KL 1, zaug 0.5, seed 0)
 PASS B needs ALL of:
  B1  sampling proxy (400 old held items, K96 R4) >= 0.6175 + 0.03 = 0.6475;
  B2  old loop (12 layers, no-pool) right >= 164 and WRONG = 0.
 (If B1 fails the loop is not run; B is then FAIL.)

Combined: only claimed if A and B both pass. Anything else is reported as not passed, with the numbers.
