# T2 PASS_LINES (written BEFORE the final runs; never changed after)
Same frozen list: the 181 functions of rb1 (20 libraries). No function added or dropped. Errors are never rounded into passes.

SCORE 1 (plain translator, dynamic Value runtime, src1 crates):
 S1a  A function is "printed" if its crate function is generated from the lifted graph (168 of 181 before T2).
 S1b  Pass = 0 mismatches on every recorded real-JS case (400 per function; output, thrown error name, args after the call).
 S1c  Goal 168/168 with 0 mismatches. Anything that still differs is listed by name with the reason.
 S1d  State-dependent cases: the recorded real outputs must not depend on hidden state of earlier cases (getTimes read module state `times` that earlier addTime cases changed). Those cases are re-recorded with a fresh module per case and addTime runs last. This is said in the report.
 S1e  Machine: TZ=UTC. Date strings: only ISO forms are parsed (V8 legacy forms like "Jan 1 2020" are NOT ported: limit).
 S1f  Math last bit: sin cos tan asin acos atan atan2 = fdlibm ports, tested bit-exact against node on 60000 args (incl. huge). pow is NOT bit-exact with V8 (0.06% of random non-integer-exponent args differ by 1 ulp): a function that uses pow counts only if its own tests show 0 mismatches.

SCORE 2 (typed Rust, no dynamic value type; ty1 printer + T2 additions):
 S2a  Printed: typed Rust with types f64 / bool / UTF-16 text / Vec / Option / structs / JsDate / Re (regex), no Value enum.
 S2b  Pass ("typed-pass") = rustc -D warnings OK AND >= 20 distinct typed inputs AND 0 mismatches vs node (value, thrown error class + message) on: generated typed inputs + the library's own recorded calls that fit the types + aimed inputs.
 S2c  "Solid" = typed-pass AND every library call recorded for it fits the inferred type (covers the library's own calls).
 S2d  "Clippy clean" = clippy -D warnings clean on the printed code (reported next to the score, not a pass condition).
 S2e  New checks (coordinator): trap strings/numbers (non-ASCII, emoji, lone surrogates, -0, NaN, Infinity, int edges, Turkish dotless i, Kelvin sign, final sigma), derived strings (substring/prefix/suffix of another string argument half the time), literals harvested from the libraries' own test files, ANTI-CHEAT (>= 3 literals in the printed function that equal recorded outputs but are not in the JS source => REFUTED). The final score 2 is the count that passes WITH these checks; the count without them is reported next to it and the difference is the number refuted.
 S2f  Target >= 2x of 39 (>= 78). If not reached it is said plainly with the number.
 S2g  Tests, not proofs. Domain = the typed inputs; values outside the inferred types are not covered.
