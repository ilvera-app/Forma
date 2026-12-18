# ZS1 PASS LINES (written before any run; never changed)
Stack: e155 learned-only stack (fl5.sh + ALPHAPOOL XDL XCLEAN XBAN) + restart (2 counterexample rounds), copied to zs1/. Same code for every size.
Sets: long30 (7 of 14 held-out projects, STEP=2), long100 (4 of 7, STEP=2), long300 (4 new projects, seeds 511-514), long1000 (new projects, seeds 611-612; as many as time allows). New seeds never used in any training set (train seeds were 1xx, 3xx).
"Right" = root built, and the final judge (exact checker with aimed + generator-alphabet questions) says it equals the true function. WRONG = built and claimed ok but judged different.
P1 ACCURACY FLAT: long300 right share and long1000 right share are each within 5 points of the long30 right share measured in the same session.
P2 WRONG = 0 at every size (every project).
P3 ROUNDS SUB-LINEAR: rounds (last round that built something, R_last) at long1000 <= 3x R_last at long30 (size grows 33x). Also reported: fit of rounds vs log(size).
P4 TIME: wall time per root at long1000 <= 3x wall time per root at long30 (total time near-linear).
P5 PARALLEL: concepts refined per round at long1000 is larger than at long30 (more work done in parallel per round), and no fixed cap on projects blocks it.
P6 FIX (one fix, step 4): counts only if it keeps WRONG 0 and does not lower right share on any size it is tried on. A fix that does not reach P1 is reported as "P1 not reached", not as a pass.
A failed line is reported as failed. No rounding, no "partly".
