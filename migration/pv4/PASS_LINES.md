# PV4 PASS LINES (written BEFORE the final result tables were read; not changed after)

Same object as PV3: A = the lifted original (LW1 term, exact JS meaning) against B = the printed TYPED Rust (pv4/rust/*.rs = pv3/rust/*.rs, 70 typed functions, unchanged text).
Kernel Lean files are not used and not touched (sha a109d06941d54fd4). Only the new folder pv4/ was written (tools were downloaded into pv4/tools/ and pv4/ref/).
The proof engine (sem.py, engine.py, rust3.py, rust_p2.py, p2eq.py, inv.py) is the PV3 engine plus these PV4 additions only: dual.py (writes every UNSAT answer a verdict depends on as SMT-LIB2),
dualcheck.py (cvc5 re-check), the MODELCHECK block in rust_p2.py, the model_check function, and the `unk` dump in p2eq.py. No proof rule was loosened.

## Words
- PROVEN-2: z3 says unsat (as in PV3) AND cvc5 1.4.2 re-checks EVERY unsat answer that the verdict used (final goals, cut-inactive checks, path-pruning checks, loop obligations) as unsat, on the same SMT-LIB text.
  Any "sat" from either solver = DISAGREEMENT = not proven. cvc5 "unknown", timeout or "cannot parse" = not confirmed: the row is then listed as PROVEN-1 (z3 only), never as PROVEN-2.
- PROVEN-1: PV3 verdict PROVEN, z3 only, cvc5 could not confirm (stated reason). Counted separately, never added into PROVEN-2.
- BOUNDED: as in PV3 (loops <= 4, Vec parameters <= 3). REFUTED: input re-run, compiled Rust exe vs real node differ. UNKNOWN: unsupported / timeout.
- Primitive claim words: PROVEN (solver, all inputs of the stated type, two solvers) / EXHAUSTIVE-BOUNDED (every input up to a stated size, against real node, or every one of the 2^16 / 1.1M code points)
  / TRANSLATION-VALIDATED (Rust port vs V8 13.6 C++ source, all doubles in a stated domain, solver) / ASSUMED (still on the trusted list).

## Lines (all must hold; a failure is listed, never rounded to a pass)
1. 0 FALSE PROOFS. No PROVEN-1/PROVEN-2/BOUNDED row has a test difference (300 typed inputs, compiled exe vs real node). A model-check disagreement (see 2) is a failure too.
2. MODEL CHECK (new). For every proven row whose symbolic terms contain no uninterpreted function after the inputs are fixed: the term of A evaluated at 200 inputs must equal what real node returns,
   and the term of B must equal what the compiled Rust exe returns. The counts agree / disagree / skipped are printed per function. Disagree > 0 = the engine model is wrong = row downgraded.
3. DUAL CHECK. Every proven row is run with DUAL=1; all dumped goals go to cvc5 (60 s each). Tiers as above. cvc5 answering "sat" on any goal z3 called unsat is reported in the first lines of the report.
4. CERTIFICATES. For a subset of goals that are pure floating-point / bit-vector (lemmas and function goals): z3 -> CNF (fpa2bv, bit-blast), SAT solver proof (DRUP), drat-trim 'VERIFIED'. The count is stated.
   The SAT solver is not trusted; z3's CNF encoding and drat-trim are.
5. PLANTED BUGS ON ALL PROVEN FUNCTIONS (including the 40 not planted in PV3): up to 5 different mutation rules per function (rules of PV3 + new rules: call swap, literal change, string change).
   Every plant must come out REFUTED or UNKNOWN. A plant that is PROVEN/BOUNDED is checked by hand: it must be an equivalent mutant (300 tests, 0 differences) and is listed as such. Functions without any applicable rule are listed.
6. PRIMITIVES (each stated with its status and bound): Math.floor/ceil/trunc/round exact forms; the Rust string helpers used by the 70 functions; the three regexes; number to text; the fdlibm routines.
   Exhaustive tests count as EXHAUSTIVE-BOUNDED only, never as PROVEN.
7. Resources: at most 2 of my processes at once, Idle priority, OMP_NUM_THREADS=2, hard timeouts, only my own PIDs killed.
8. TRUST.md lists every assumption before (PV3) and after (PV4); an assumption is "removed" only when the matching proof exists in the files named there.

## What is NOT claimed
- No claim about node itself (V8 13.6) beyond the C++ source text of ieee754.cc that was compared; whether the node binary runs that exact source is tested, not proven.
- Large arguments of sin/cos/tan (|x| > 2^19*pi/2) go through kernel_rem_pio2 (loops); if not covered by the translation validation this is said in the table.
