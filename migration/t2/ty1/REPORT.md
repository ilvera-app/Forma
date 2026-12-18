# TY1: type understanding -> typed Rust (2026-11-25)
(Written by a helper agent; saved by the main session.)
## Summary
1. Types inferred from source + the library's own recorded calls (127 of 180 functions called by library code) + runtime values + Rust's checks.
2. Typed printer: f64, bool, UTF-16 text, Vec, Option, structs, Result; NO dynamic value type.
3. Typed Rust that compiles and matches node: 21 -> 39 of 181 (0 mismatches on ~200 typed inputs each; tests, not proofs).
4. Solid: 26 cover 100% of the library's own calls; 2 are wrongly typed (percentile greaterThanHundredError, getPsValue) and must be dropped; 11 narrower.
5. Clippy clean on 20 of 39.
6. 142 still not printable: new/Date/Buffer, regex, last-bit Math, unions, closures, try/catch.
Files: ty1/ (obs.mjs, types.mjs, tprint.mjs, run.mjs, out/).
