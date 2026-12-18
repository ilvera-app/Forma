# fix_dyn: dynamic types, null/undefined, typeof, throw as behaviour (2026-11-23 night, 75-min blocker helper)
(Written by a helper agent; saved by the main session. Main session counted results_s0/s1.json: 42 functions, 39 BUILT, 2 WRONG, 1 can't: matches.)

## Summary
1. Core copy extended with null, undefined, typeof/is-null, a?.b, ??, THROW (outcome "throws Name: msg"), try/catch, JSON.parse. Two evaluators (interpreter + printed JS in node) agree on ~70,000 checks.
2. Split rule: a wish over a union input splits BY RUNTIME TYPE, one sub-wish per type (general, not per case). Edge questions per type member.
3. 42 functions (HAND-GENERATED, real-shaped: no real TS source is on disk): 39 built with 0 wrong, 2 WRONG, 1 can't.
4. Throws: 14,778 of 14,783 held-out throw cases reproduced exactly (same error class and message).
5. The 2 WRONG (checkAge, configA): a data-picked condition right on samples but wrong at -0 (3 of 1,550 and 5 of 1,515 inputs). Reported as failures.
6. Limits: generated functions; number lists only; no closures/map/Object.keys; plain enumeration up to size 6; no proof, only tests.

## Files (fix_dyn/)
dyn.ts, funcs.ts, run.ts (`SHARD=0/2 node run.ts`), results_s0/s1.json, out_s*.txt, results_run1.json (first run: 4 WRONG, 3 can't).
