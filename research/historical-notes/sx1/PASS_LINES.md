# SX1 PASS LINES (written 2026-11-25 BEFORE the final runs; never changed after)

What is checked: two versions of one function are the SAME for all inputs. Version A = the lifted original (LW1 terms, lw1/ts/lift.mjs).
Version B = (a) a rebuilt/simplified/restructured concept version (sx1/transform.py), or (b) the printed Rust (lw1/out/rust/*.rs), or (c) a planted bug.
Tool = z3 SMT solver (version 4.x python package). No Lean kernel is used in this run (the Lean files stay unchanged).

## Words (fixed)
- PROVEN = unbounded. z3 says: there is NO input in the input domain on which A and B differ (value, bits of numbers incl. NaN and -0, or failure kind). No loop-bound cut and no domain cut can be reached (all cuts unsatisfiable or none made).
- BOUNDED = z3 proof only inside stated bounds. The bound is always printed: loops run at most B iterations (B = 3 for the census, B = 4 for the final runs), and/or inputs are primitives only (no objects). Everything outside the bound is NOT claimed.
- REFUTED = z3 gave an input, and that input was RE-RUN in node (A and B both run by the LW1 evaluator, A also by the real library function) and the results really differ. A solver difference that node does not reproduce is NOT a refutation: it is UNKNOWN.
- UNKNOWN = a construct outside the supported subset (listed by name), a solver timeout, or a non-reproduced candidate. Never counted as proven.
- Input domain D: undefined, null, booleans, every IEEE double (NaN, -0, infinities), every UTF-16 string of any length, and "outside objects" whose property reads and method calls are pure unknown functions (same on both sides). Not in D: BigInt, Symbol, getters, valueOf/toString side effects, mutation of argument objects. Hard primitives (string to number, number to string, regex test, trig, exp, log, pow, string order, upper/lower case, trim) are UNINTERPRETED functions: equal on both sides by definition. A proof through them is sound; a difference found through them is only a candidate (see REFUTED).

## Lines (all must hold; a failure is listed, never rounded to a pass)
1. 0 FALSE PROOFS on planted bugs: every planted difference that node can show (found by >= 2000 tests per bug, or by a confirmed witness) is NOT counted PROVEN and NOT BOUNDED-equal. One violation = FAIL of the whole run.
2. Planted-bug control size: >= 300 planted differences over the 181 functions (operator swaps, constant changes, negated conditions, plausible-but-wrong rewrites such as x+0 -> x, a<b -> !(a>=b), i++ -> i+=1, for -> while with continue). "Equivalent" plants (no test difference found) are listed apart and may be proven equal; they are not counted as caught or missed.
3. Every PROVEN / BOUNDED pair is re-checked by tests: >= 200 inputs per pair (all inputs that give a value or a failure), real library function in node vs B run by the LW1 evaluator, 0 mismatches. A mismatch withdraws the proof and is reported as a FALSE PROOF (line 1 violated).
4. Every REFUTED has a confirmed input printed (node results of A and B shown).
5. Model check: symbolic model of every supported original function vs real node on >= 40 recorded primitive inputs per function; mismatches are listed per function; a function with a model mismatch has all its proofs withdrawn (UNKNOWN).
6. Rust: the 21 printed functions are tried as: printed Rust text parsed and run symbolically with Rust meaning vs lifted original. Inputs are the printer's types (f64, UTF-16 string, bool). PROVEN / BOUNDED / REFUTED / UNKNOWN reported per function, same rules. Failure kind equality only (Ok vs Err), as in lw1 PASS_LINES line 5.
7. Table per library: proven / bounded / refuted / unknown for (a) original vs simplified version, (b) original vs Rust. Numbers come from sx1/out/*.json written by the run script; unsupported reasons are counted by name.
8. Time and resources: <= 2 processes, Idle priority, solver timeout per query 40 s, per function wall limit 300 s. A timeout is UNKNOWN.
