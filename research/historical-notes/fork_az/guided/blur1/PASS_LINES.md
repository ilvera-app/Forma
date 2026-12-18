# BLUR1 pass lines (written 2026-12-10 07:35, BEFORE any result)
World: 8-bit integer expressions / loop steps (exact: all 65,536 inputs of x,y checkable). "Old" = bottom-up enumeration with
observational equivalence (what exp2 / loop2 do). Each idea has an exact ablation (same code, one switch). Failures stay failures.

E1a FORWARD abstraction (partial program with holes, known-bits / interval, drop if target impossible), straight-line + loop steps:
  - soundness: 0 violations on >= 5,000,000 random (partial program, completion, input) checks per domain.
  - PASS if >= 10x fewer complete programs than the same search with pruning OFF at the largest size, AND the ratio grows over >= 3 sizes.
  - "beats old" only if wall time is also lower than bottom-up enumeration on the same tasks. Reported separately.
E1b BACKWARD blur (requirement = value + don't-care mask pushed down, looked up in a bank):
  - PASS if >= 10x lower median wall time than old at the largest size old solves for >= half of tasks, AND ratio grows with size,
    AND 0 wrong programs (all 65,536 inputs).
  - ablation: same code with don't-care handling OFF (only exact inverses).
E2 BLURRY SPEC FIRST (small widths first / low bits first in the loop2 C tester): PASS if >= 2x less time than random order on same candidates.
E3 COMPOSE (chains of 2,4,8,16,32 parts):
  - split GIVEN: PASS if all exact and time vs parts is linear (linear fit beats exponential) - this is by construction, labelled so.
  - split FOUND from end input/output only: PASS only if >= 80% of 4-part chains are solved AND 8-part chains >= 50% (not by construction).
  - split FOUND for independent outputs (dependency probing): PASS if linear to 32 outputs, 0 wrong.
E4 SHARPEN IN ROUNDS on big targets (20-200 nodes), exact on all inputs:
  - case-structured targets: PASS if >= 80% solved at >= 40 nodes where old solves 0%.
  - unstructured targets (random trees): same line. (Expected to be hard.)
E5 COMBINED: PASS if largest size solved (>= 50% of tasks) at 1 s, 10 s, 100 s is >= 2x old on at least one family; per family, never averaged.
E6 PROJECT 20-50 functions: all functions exact; 0 inconsistencies after build and after a contract change (all inputs);
  change costs < 25% of a full build and rebuilds only functions that depend on the changed one.
