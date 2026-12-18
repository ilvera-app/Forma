# PASS LINES (written BEFORE any measuring), fork Arena E1 + E2, 2026-12-06
Rule: a miss is reported as a FAIL. No rounding up.

## E1 ENGINE (C, gcc -O3, size-indexed, behaviour-vector dedupe, hash-consed)
Number world (primary config, fixed now): values = int8 with wrap-around (two's complement), 32 inputs x = -16..15,
leaves x, 0, 1, 2, 3 (size 1); neg, abs (size = 1 + child); add, sub, max, mul (size = 1 + left + right).
No commutative pruning in the primary config (pure behaviour dedupe).
- E1-a SPEED: >= 5,000,000 candidate evals/s on ONE core (total evals / wall seconds, enumeration to size 11, Idle priority; also report CPU seconds).
- E1-b DUPLICATES: >= 80% of candidates at size 11 are dropped as duplicates (dup = evaluated - new behaviour). Also report cumulative.
- E1-c REPRODUCIBLE: two runs and a second build (-O0) give the identical checksum of all stored behaviours and counts.
- E1-d BOOL WORLD: the same engine idea on 6 boolean variables (1 u64 per program): >= 5M evals/s too.
- E1-e REFERENCE: sample of native winners/programs re-run in the exact lw1 interpreter (node, lw1/ts/lw1.mjs) with the same wrap rule: disagreement < 1%.
Also reported (not pass lines): same run with int32 values (the R5 replica), and with commutative pruning.

## E2 WORLD + JUDGE (boolean, 6 variables, 64 inputs = one 64-bit word)
Ops: and, or, xor, not; leaves x0..x5, 0, 1 (size 1 each); size = node count.
- E2-a EXHAUSTIVE: shortest program found for EVERY function of min size <= 8 (bottom-up, exhaustive by construction; a function first seen at size s has min size s).
- E2-b INDEPENDENT CHECK: (1) per-size counts of distinct functions equal an independent Python computation (separate code, no dedupe-by-hash trick: raw tree enumeration) for all sizes it can reach (>= size 5); (2) on a 1000-function sample from sizes <= 8, Python evaluates the printed program per assignment and gets exactly the native word, and the native min size is not beaten by an independent Python dedupe-DP up to the size it can reach. Exact match required (0 mismatches).
- E2-c LADDER REPORT: number of functions per minimal size (<= 8, further if memory allows). Rich if counts grow steadily and not exhausted; trivial if the count stops growing or the world is fully covered quickly.
- E2-d SENSE TEST on 10,000 random compositions of the R2 combinators (both, either, fallback, cond, restrict, on, dual, pipe_not; plus map, filter, fanout, inverse which are ILL-TYPED here and must be rejected by S0).
  Intent = set of functions f:{0,1}^6->{0,1}; atoms = rows/tables and laws (monotone, antitone, symmetric(i,j), independent(i), self-dual, complement-invariant, flips(i), below(w), above(w)).
  Fast path ("solver"): type check S0; exact contradiction S1 by 2-SAT over all 2^64 functions (case compile); realizable S2 = a function of min size <= 7 satisfies it (cheap budget); trivial S3 = min size <= 2 or > 10% of all functions of size<=7 satisfy it; parts load-bearing S4 = dropping any top-level conjunct strictly increases the satisfying count.
  Brute force (independent code, direct per-input semantics): same gates over ALL functions of min size <= 8.
  PASS: (i) 0 false "contradictory" (solver says contradictory but brute force finds a satisfying function); also every SAT model from 2-SAT must satisfy the direct semantics (0 failures);
        (ii) >= 95% agreement of the final verdict category with brute force on the non-contradictory, well-typed compositions;
        (iii) >= 10% of all 10,000 compositions end "sensible" (S0-S4 pass) AND their minimal sizes spread over >= 4 different sizes (3..8);
        (iv) 30 examples hand-checked and written down.
Machine rules: Idle priority, <= 2 processes, ~1.2 GB each, outputs < 300 MB.
