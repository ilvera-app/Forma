# R8: RUST as the test output language (2026-11-24 evening)
(Written by a helper agent; saved by the main session. Main session read out/suite_*.json and control.json: compile ok on all suites; control 29 of 40 caught.)

## Summary
1. A std-only Rust runtime crate `jsrt` with exact JS semantics (NaN, -0, number-to-text, UTF-16 text, lists, records as structs, SUM sort as an enum, failure as Result) + a printer to typed Rust CRATES with MODULES + a JS-vs-Rust checker.
2. All generated crates compile with 0 errors and 0 warnings (-D warnings); clippy clean (R6 needs 1 allow, m16c 6, all from degenerate programs).
3. real1: 175 of 175 real functions in Rust: 0 mismatches on 1,072,039 cases. m16c sample: 644 functions: 0 mismatches on 4,312,262 cases.
4. R6: the known wrong `unescape` (built as identity) shows 258 mismatches: the checker catches it; Rust equals the rebuilt program everywhere (printer faithful).
5. jsrt: 23 core ops and 52 of 53 runtime primitives with 0 differences vs node; pow stays UNSAFE.
6. Architecture: one module per cluster, record structs in types.rs, pub only for used-by-others, private helpers inside, names from READ or from what the body does; no unsafe, no global state.
7. Planted-mutant control: 29 of 40 caught (72.5%; line 90%: FAIL); the 11 misses (literal+1, floor->trunc) look like equivalent mutants in dead toy parts (not proven).
8. Readability modest: real1 names mostly folder-based (<anon> functions); m16c names generic (negate_number_group).

## Files (model/r8/)
PASS_LINES.md, jsrt/, ts/ (print8.ts, run8.ts, prims8.ts, coreops8.ts, control8.ts), out/, work/<suite>/src/*.rs.
