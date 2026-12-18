# PV3 PASS LINES (written BEFORE the final result tables were read; not changed after)

What is checked: A = the lifted original (LW1 term, run symbolically with exact JS meaning) against B = the printed TYPED Rust
(t3/ty1/out/rust, the 70 typed-pass functions; user part cut out into pv3/rust/*.rs, rtlib is the runtime), and planted bugs in that Rust.
Tool = z3 4.x (no cvc5/Bitwuzla needed: the timeouts were removed by a better encoding, see "What is new").
The Lean kernel is not used and not touched (sha a109d06941d54fd4: no file under knowledge/ or model/ was changed; only the new folder pv3/ was written).

## Words (same as PV2)
- PROVEN: z3 says no input of the printed types makes A and B differ (values incl. NaN, -0, failure kind), no loop cut, no object cut.
  A PROVEN through unbounded loops says `mode: loop-invariant` (+ the facts). A PROVEN that used callee summaries lists them (`summ_used`).
- BOUNDED: equal only inside a stated bound (loops <= 4 iterations; Vec parameters of length <= 3).
- REFUTED: an input is printed and was re-run: compiled Rust exe vs real node differ.
- UNKNOWN: unsupported construct (named) or solver timeout (counted). Never a pass.

## Lines (all must hold; a failure is listed, never rounded to a pass)
1. 0 FALSE PROOFS: no PROVEN/BOUNDED row has a re-run counterexample (300 typed inputs each: compiled Rust vs real node, incl. Date/record/Vec values).
2. Planted bugs in the printed Rust: every plant that testing can tell apart must be REFUTED or UNKNOWN, never PROVEN/BOUNDED.
   A plant that comes out PROVEN is checked by hand: it must be an equivalent mutant (300 tests, 0 differences) and is listed as such.
3. Every PROVEN row was re-tested (300 inputs, 0 mismatches). Every REFUTED row has the input and both results.
4. Loop proofs (mode loop-invariant) are accepted only when: entry, step and lockstep obligations were all discharged by z3 (a solver timeout = failed),
   and the result is only an upgrade of a BOUNDED/UNKNOWN row. A loop with a constant trip count (decided without a solver) is unrolled exactly (finite, no cut).
5. Compositional proofs: a callee summary (one uninterpreted function used by BOTH sides) is used only when the callee itself is PROVEN (unbounded, only `ret` paths,
   primitive arguments). The caller row says which summaries it used.
6. Resources: at most 2 processes, Idle priority, OMP_NUM_THREADS=2.

## What is new in PV3 (each is a proof obligation or an assumption listed below)
- Index lemmas (lemmas3.py, data/lemmas3.json): printed-Rust helpers clamp_idx / rel_idx / code_at(char_at) == the JS spec, proven by z3 over pure FP + 64-bit vectors for ALL doubles and every string length < 2^32
  (no Int, no Seq inside the lemma: that is why PV2 timed out). Then the Rust side uses the spec term itself (alias) -> both sides give the same term.
- Reflexivity: the same term on both sides is equal without asking the solver (Object.is is reflexive, also NaN).
- A real bug in the PV2 spec found and fixed: `str[x]` for |x| >= 2^53 read element 0 (JS gives undefined). Rust side shared the code so it was invisible to proofs; node tests did not reach it.
- Date = heap object over its millisecond f64 (TimeClip on construct), records = named fields (JS camelCase key == Rust snake_case field, order ignored), Vec results = arrays of fixed length, Vec parameters = every length 0..3 (BOUNDED).
- Constant tables: balanced decision tree over index bits; ToInt32 / unwrap_or pushed into the tree.
- Constant-trip-count loops unrolled exactly (moon / sun tables).
- Callee summaries (compositional proofs).

## Assumptions that remain (listed, not proven)
(a) lifted LW1 term == real JS (by construction of the lifter; tested before, 0 mismatches).
(b) Hard primitives are the SAME uninterpreted function on both sides: string<->number parse/print (except where both sides are concrete), trig/exp/log/pow (JS Math.* vs rtlib fdlibm port),
    string order, case change, trim, split/join, regex test (rtlib regex engine vs JS RegExp: only tested by differing inputs, not proven).
(b2) JS Math.round is stated as its floating-point form (floor, then +1 when the fraction is >= 0.5; -0 kept; |x| >= 2^52 unchanged); this form is tested vs node (jsround_test.mjs), not proven equal to "floor(x + 1/2) in exact arithmetic".
(b3) The Rust helper terms in rust2.py are TRANSCRIPTIONS of rtlib.rs. The index helpers are proven (lemmas3). The link transcription == real rtlib.rs source is tested (compiled Rust vs node), not proven.
(c) process.env has no PARSE_LINK_HEADER_* variables; typed-array tables are the values the REAL module computes in node.
(d) `X.unwrap_or_else(|| pure_expr)` is evaluated eagerly (the printed closures are pure). Closures without captured variables are treated as local functions.
(e) Option<f64> parameters are None or a number; strings are UTF-16 code unit sequences of length < 2^32 (JS maximum is 2^29-24); Date parameters are NaN or an integer |ms| <= 8.64e15.
(f) `new Date()` / `JsDate::now()` is one unknown value (the clock), the same on both sides.
(g) Record equality ignores key order (a Rust struct has no key order); keys are compared after camelCase -> snake_case.
(h) Vec parameters: BOUNDED to length <= 3. A Vec(argument) summary is not used.
