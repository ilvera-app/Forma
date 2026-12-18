# Road to 95% PROVEN (proposal, untested). From pr1 census of 135 not-proven.
Need: 172 of 181 proven. Now 51 checked (+5 pending plant check).

Order (biggest first, each with plant check on every new proof):
1. Prover glue, cheap (P1 6 + P2 rest + R1 done): build prover against the t4 runtime; pass types whole. ~+8.
2. Two types in one value (T1 18) + recursive types (T3 5): emit a Rust enum per value (e.g. Str|Arr), prover models each case. ~+15-20.
3. Built-ins / regex / other JS (T4 9, T8 7, T9 8): add typed versions + proven models of Date, RegExp subset, Object/Array helpers. ~+15-20.
4. Mutation + callbacks (T7 11, T5 9, T6 5): ownership-style rewrite (&mut, closures); prove with loop/frame rules. Hardest. ~+15-20.
5. Any-typed inputs (T2 16) and outside packages (T0 10): infer type from all call sites; migrate the dependency too (bn.js etc). ~+15-20.
6. Solver timeouts (P3 10, P4 3, P5 1): split goals, symbolic execution per path, longer limit. ~+10.
Honest risk: steps 4-5 may need a dynamic JS value fallback; proofs there are much harder.
Where the AI part can help (fair test, checker labels every guess): guess the types (step 5), guess loop invariants and goal splits (step 6). Guess many, prover checks.
