# RB1 PASS_LINES (written 2026-11-25, BEFORE any realiser / checker / Rust run). Never changed after.
(What was run before this file: only the function inventory (names) to freeze BENCH.md, and READ (typed tables) on the 20 libraries to see that it does not crash. No net, no realiser, no checker, no Rust.)

THE SCORE is the RESULT, not a pass line: share of ALL functions of BENCH.md (181) rebuilt exactly. No target number. A low number is a true number.

R1 LIST FROZEN: the list of libraries, versions and functions is in BENCH.md and is not changed after any run. Functions that READ cannot load or that have no usable table stay in the count as can't.
R2 WRONG 0: every function counted "rebuilt" has 0 mismatches against the REAL JS on fresh inputs (>= 1000 per function where the input space allows: aimed + literal + mutation + object-field + random;
   inputs not used for building; hang inputs left out and counted). Rust is compared the same way (Rust vs real JS). ANY mismatch found later (hand check, Rust check, extra run) removes the function from "rebuilt"
   and is printed as WRONG in the report. A WRONG found counts AGAINST the pipeline: the report says "WRONG n". The score stays "rebuilt minus mismatching".
R3 EVERY CAN'T HAS A REASON: functions = rebuilt + can't, per library and in total. No function missing, none silently dropped. Each can't has ONE reason code from a fixed list and a text.
R4 LABELS: "proven" only if a K2/Lean trail exists for that function (none is expected: proven = 0 unless a trail is really made). Otherwise "tested" (exact-checked vs the real function on the input kinds above). No proof claimed without a trail.
R5 NO HAND-WRITTEN LIBRARY CODE: every rebuilt body is net + realiser (+ DX1 sketch-and-fill) output, printed by the printer. Hand-written = readers, drivers, scripts only. A constant program (fits only one value) is NOT rebuilt.
R6 RUST: one crate per library with at least one rebuilt function, compiled with RUSTFLAGS=-D warnings and cargo clippy -D warnings. A crate that does not compile = its functions count as "rebuilt in checker, Rust failed" and are reported separately; the main score uses the checker result AND Rust result both (a function counts only if both agree with real JS; if Rust cannot print it, it is reported as its own number, not hidden).
R7 PUBLIC-API SHARE: reported next to the main score (rebuilt public / all public).
R8 HAND CHECK: 20 rebuilt functions read by hand (or all, if fewer than 20 were rebuilt). Result printed, including any that are "right on the table but not the real function".
R9 DOMAIN NOTE (always printed): "rebuilt" = equal to the real JS on the input types the reader inferred or probed, not on every JS value.
Honesty: the score is never rounded up; "partly" is not a result; every number is looked at with examples before it is believed.
