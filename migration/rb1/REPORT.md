# RB1: the REAL MIGRATION BENCHMARK = main score (2026-11-25)
(Written by a helper agent; saved by the main session. Main session read out/score.json: total 181, rebuilt 7, checker-only 3, WRONG 3, can't 168.)

## THE SCORE (baseline): 7 of 181 functions = 3.9%; public API 0 of 47; proven 0; WRONG 3 (FAIL).
- 20 held-out real libraries frozen in BENCH.md before any rebuild run.
- 3 wrong ones: 1 caught by the fresh check, 2 only by hand (jsonpointer untilde: "~" lives in a module-level regex, never in the test inputs; word-wrap trimEnd: no "\n" in inputs).
- Can't, ranked: no program found 38, loops 36, reader gets no good rows 31, object fields/throw 15, constant on fresh inputs 14, string building 8, regex 7, constant-only 7, closures 5, dependency 3, other 4.
- Bigger budget: 0 more; project graph: 0 calls used; DX1 hybrid not integrated (old vocabulary).
## Work list: (1) aimed inputs from MODULE-LEVEL literals/regexes + fn/Map/Set values (WRONG 0 first); (2) READ good rows for the 31; (3) real loops (36); (4) Rust for "any"/objects.
Re-run: bash rb1/run_bench.sh (about 1 hour).
