# P2 PASS LINES (written before the final result tables were read; not changed after)

What is checked: A = the lifted original (LW1 term, run symbolically with exact JS meaning) against B =
 (c) the rs1 restructured version, (b) the printed TYPED Rust (ty1/out/rust), (control) planted bugs.
Tool = z3. One small goal per pair of paths (A path x B path). Lean kernel is NOT used and not touched (sha a109d06941d54fd4 stays; no file under knowledge/ or model/ is changed).

## Assumption (stated, not proven here)
(a) lifted LW1 term == real JS: by construction of the lifter; tested before with 0 mismatches. Re-tested here: the symbolic model of A is run against real node on recorded inputs (model check).
Hard primitives (string to number, number to string, regex match, trig, exp, log, pow, string order, case change, trim) are UNINTERPRETED: the same function on both sides.
A proof through them is sound only if the printed Rust helper really equals the JS one (assumed, same as in sx1). A difference found only through them is a candidate and is re-run for real.

## Words
- PROVEN: z3 says no input of the stated input set makes A and B differ (values incl. NaN, -0, failure kind). No loop cut, no object cut.
- BOUNDED: proof only inside a stated bound. Always one of: loops run at most 4 iterations (inputs that need more are not claimed); inputs are primitives only (no outside objects; a difference exists only with an object that was not reproduced).
- REFUTED: an input is printed and was re-run: for JS pairs node runs the real library function against B; for Rust the compiled Rust program runs against real node. The results really differ.
- UNKNOWN: unsupported construct (named), solver timeout (counted), or a candidate that did not reproduce. Never counted as proven.
- Rust input set: the printed types (f64, UTF-16 string, bool, Option<f64>), nothing else. Error compared by class; message text compared only when both sides have one.

## Lines (all must hold; a failure is listed, never rounded to a pass)
1. 0 FALSE PROOFS: no PROVEN pair has a re-run counterexample. (Counted in the table as FALSE-PROOF; must be 0. A BOUNDED pair whose counterexample lies outside the bound is shown as REFUTED, counted apart as "escape".)
2. Planted-bug control: for every planted difference that testing can show (>= 1 real differing input in 1500 JS tests or 300 Rust tests, or a confirmed witness), the verdict must be REFUTED, never PROVEN/BOUNDED. Plants that no test can tell apart are listed apart. Rust: bugs are put into the printed Rust text and the mutant is compiled.
3. Every PROVEN/BOUNDED pair is re-tested: JS pairs 400-1500 node inputs (objects included unless the proof is prim-only), Rust pairs 300 typed inputs (compiled Rust vs real node). 0 mismatches.
4. Every REFUTED has the input printed with both results.
5. Model check of A against node (recorded inputs): mismatches listed per function; a function with a mismatch has all proofs withdrawn.
6. The result table (per library, before = sx1: 2 proven; after = p2) comes from data/p2out/*.json written by the scripts. Unsupported reasons are counted by name.
7. Resources: <= 2 processes, Idle priority, OMP_NUM_THREADS=2, solver 4 s then 25 s per goal, 150 s per pair.
