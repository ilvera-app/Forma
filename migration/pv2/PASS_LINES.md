# PV2 PASS LINES (written BEFORE the final result tables were read; not changed after)

What is checked: A = the lifted original (LW1 term, run symbolically with exact JS meaning) against B = the printed TYPED Rust
(t2/ty1/out/rust, the 61 typed-pass functions; rtlib is the runtime), and planted bugs in that Rust.  Tool = z3.
The Lean kernel is not used and not touched (sha a109d06941d54fd4: no file under knowledge/ or model/ was changed; only the new folder pv2/ was written).

## Words (same as P2)
- PROVEN: z3 says no input of the printed types makes A and B differ (values incl. NaN, -0, failure kind), no loop cut, no object cut.
  A PROVEN through loops must say which loop pattern it used (field `mode: loop-invariant`, with the invariant facts printed).
- BOUNDED: equal only inside a stated bound (loops <= 4 iterations; or primitive inputs only).
- REFUTED: an input is printed and was re-run: compiled Rust exe vs real node differ.
- UNKNOWN: unsupported construct (named) or solver timeout (counted). Never a pass.

## Lines (all must hold; a failure is listed, never rounded to a pass)
1. 0 FALSE PROOFS: no PROVEN/BOUNDED row has a re-run counterexample (300 typed inputs each: compiled Rust vs real node).
2. Planted bugs in the printed Rust: every plant that testing can tell apart must be REFUTED or UNKNOWN, never PROVEN/BOUNDED.
3. Every PROVEN row was re-tested (300 inputs, 0 mismatches). Every REFUTED row has the input and both results.
4. Loop proofs (mode loop-invariant) are accepted only when: entry, step and lockstep obligations were all discharged by z3 (a solver timeout = failed),
   and the result is only an upgrade of a BOUNDED/UNKNOWN row (never a downgrade).
5. Resources: at most 2 processes, Idle priority, OMP_NUM_THREADS=2.

## Assumptions that remain (listed, not proven)
(a) lifted LW1 term == real JS (by construction of the lifter; tested before, 0 mismatches).
(b) Hard primitives are the SAME uninterpreted function on both sides: string<->number parse/print (except where both sides are concrete), trig/exp/log/pow (JS Math.* vs rtlib fdlibm port),
    string order, case change, trim, and regex test (rtlib regex engine vs JS RegExp: only tested by differing inputs, not proven).
(b2) The Rust helpers used by the prover are TRANSCRIPTIONS (rust2.py r_* functions) of rtlib.rs. Proven by z3 equal to the JS meaning (lemmas.py, data/lemmas.json):
    only those marked `proven` there. The link transcription == real rtlib.rs source is tested (compiled Rust vs node), not proven.
(c) process.env has no PARSE_LINK_HEADER_* variables (parse-link-header checkHeader); typed-array tables (content-type CHAR_MAP) are the values the REAL module computes in node.
(d) `X.unwrap_or_else(|| pure_expr)` is evaluated eagerly (the printed closures are pure).
(e) Option<f64> parameters are None or a number; strings are UTF-16 code unit sequences of length < 2^32.
