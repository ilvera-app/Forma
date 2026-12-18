# CP1 PASS_LINES (written 2026-11-27 BEFORE the re-judge run; never changed after)
Order of work: recordings were made first (rec/, from the REAL libraries only), then this file, then the re-judge of the old outputs. No old output was run against the new recordings before this file was written.

## Words (the LEVEL of a function, per owner 2026-11-27: "we need real formal verification, not only fuzzing")
- PROVEN   = a formal proof, for ALL inputs in the stated domain (p2 prover, z3, no loop-bound cut). Only PROVEN may be called "verified".
- BOUNDED  = formal proof only inside stated bounds (loop bound / primitive inputs only). Never called "verified".
- TESTED   = record / replay / fuzz only (no proof). Never called "verified", never "proven".
- REFUTED  = a real input where the candidate differs from the real library, confirmed by running the real function in node again.
- The level comes from p2/out/RESULTS.json (read only) for the exact artifact p2 proved (the lw1 printed Rust, 21 programs). Any other artifact is TESTED at best, because no proof was made for it.
- A proof that cp1 replay contradicts is printed as FALSE PROOF and the level becomes REFUTED.

## Gate rules (a function passes the GATE only if ALL hold; for non-Rust candidates only G1, G2, G3b apply)
G1 LOCK: recording sha256 equals the lock AND the library source fingerprint equals the one recorded. Edited recording = FAIL.
G2 REPLAY: 0 mismatches on every replayable recorded case, and >= 20 replayable cases. Cases outside the candidate's input domain (typed Rust) are counted and listed, never counted as passes.
G3 ANTI-CHEAT: >= 3 distinct recorded OUTPUT literals (string of length >= 2, or number with >= 3 significant digits, taken from the recording's out values) that appear as literals in the candidate Rust code and NOT in the original source = FAIL. (rust-anything uses the same threshold of 3.)
G3b TESTS MAY NOT DROP: the number of replayed cases of a candidate may not be smaller than in cp1/out/baseline.json (first run writes it).
G4 NO UNWRAP: if the recording has a failing (throwing) case for the function, its Rust body may not contain unwrap() / expect( / panic! / unreachable! / todo!.
G5 SIZE CAP: code lines of the Rust function <= 3 x code lines of the original function + 50.
G6 ERROR PATHS: every error path in the candidate (Err( / return Err / ?) needs a recorded failing case; and an original with a `throw` needs >= 1 recorded failing case.
G7 BUILD: `rustfmt --check` clean, `clippy -D warnings` clean, the candidate compiles with `-D warnings`.
A function "passes the gate" only if G1..G7 all hold. A function that passes the gate with level TESTED is "gate-passed, tested". Never "verified".

## Re-judge (what is run)
R1 src1 Rust (20 crates, the 151 functions src1 reported as Rust-equal to node) vs the new recordings.
R2 ty1 typed Rust (the 39 typed-pass functions) vs the new recordings, in-domain inputs only; out-of-domain counted.
R3 lw1 terms (the 181 functions lw1 reported "pass") evaluated by the LW1 evaluator vs the new recordings.
R4 lw1 printed Rust (21 programs, the ones p2 tries to prove) vs the new recordings; level taken from p2.
R5 the ck1 checker-accepted programs (2 rebuilt + 4 checker-only): only through their src1 / lw1 / ty1 counterparts of the same function (their own mg2 program text is not replayed here; stated in the report).
R6 Every refutation is printed with a real input; the input is run in node again (fresh load) and the real output is shown.
R7 Two honest scores per function set under the gate: (1) translator = src1 + lw1 Rust; (2) typed = ty1. Never a rounded pass.

## Limits kept in the open (printed in the report)
- Error text of engine errors (V8 messages) is compared by name only. Non-engine error messages are compared exactly.
- Rust candidates are replayed on values their wire format can hold (no Map/Set/BigInt/typed arrays/prototype objects); the rest is counted as "unrepresentable", not as passed.
- Rust mismatch path for src1 is coarse (out vs throw), the exe prints only the first mismatch of a run; cp1 bisects to single cases.
- Harvest of the library's own tests is static (calls with literal arguments only; table-driven tests are not found).
- PROVEN exists only for what p2 proved. This run does not prove anything itself.
