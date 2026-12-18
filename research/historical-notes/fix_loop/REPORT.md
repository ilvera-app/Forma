# fix_loop: input relevance for boxes + loops as fold with record state (2026-11-23 night, 75-min blocker helper)
(Written by a helper agent; saved by the main session.)

## Summary
1. Input relevance (swap one input's value with another row's and ask again; drop inputs that never change the output): works, kept 144 of 643 inputs.
2. It helps only when boxes carry foreign variables: all-variables boxes base 0/10 -> 3/10, 0 WRONG. With boxes that get only their own inputs, nothing to drop (4/10 vs 4/10). So it is NOT the cause of cut1's tiny-box failures.
3. For cut boxes the probing needs the old region code (measurement only); for the program's own parameters it is real.
4. Loops as fold + per-step state box: 1 of 14 built (a trivial constant case), 13 can't, 0 WRONG. NOT solved.
5. Prefix traces (ask the old program on xs[0..k]) DO give the state after each step from outside when the result exposes the state; but the step boxes (size 20-30 with a record state) are too hard for the builder.
6. Hidden loop state (not visible in the result) cannot be seen from outside: asking for inner state would be an owner decision.
7. Generated loops only; 14 of 24 ran before the time limit.

## Files (fix_loop/)
relev.ts, cutbox.ts, cutrun2.ts (ALLV=1), loopsplit.ts, st.cjs, results/, loops.log.
