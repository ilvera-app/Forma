# blame1: a failed check points to the guilty box (quick signal, 2026-11-23 evening)
(Written by a helper agent; saved by the main session. Main session re-ran `node sm.cjs`: matches.)

## Summary
1. On a counterexample, the sketch is kept: the failing row is added to the root wish and replayed down; the node that cannot take the new row is the GUILTY box; it is re-proposed first with that row in its sub-wish (CEGIS style).
2. Big 10: old 1, blame 1. Mid 10: 4 vs 4. Mid 40: 15 vs 17 (+2, inside noise). 0 WRONG everywhere.
3. Finding the guilty box WORKS (7 of 7 counterexample rounds). Fixing it rarely completes (1 of 8 fixes was a complete subtree).
4. Counterexamples are rare (7 in 40 mid programs): most failures happen before any program is built (out of time, rounds used up), so the idea has little room until more programs get built.
5. Verdict: "blame finds the box" shown; "blame helps building" NOT shown. Keep as a part for later (useful once builds are more common; also in long tasks).

## Files (toyworld/blame1/)
sketch.ts (BLAME=1), run.ts, configs/old.json, configs/blame.json, signal.sh, sm.cjs, results/.
