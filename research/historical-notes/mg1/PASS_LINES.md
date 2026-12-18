# MG1 PASS_LINES (written BEFORE the full runs, 2026-11-25). Never changed after.
(Before this file I only ran: READ on the 6 libraries (to look at tables) and a 2-item smoke test of the pipeline. No full realiser run yet.)

Libraries: 3 from FT1 (string-similarity, fill-range, dequal = 27 functions) + 3 new small held-out ones (js-levenshtein, ini, parse-numeric-range; 0 items in data_night train).
"Before" = FT1 for the first 3 (3 of 27 rebuilt). For all 6 the "before" is the ABLATION "ft1like": same net, same realiser, same budget, but the OLD READ habits
(every parameter "any", random probes, other packages / node built-ins not followed). The ablation is NOT the old reader program; it is a stand-in, and I say so.
Rebuilt = exact-checked against the REAL function and the program is not a constant (same rule as FT1).

P1 HANGS: 0 crashes from hangs. Every call of a real function has a time limit. A never-ending call becomes a "hangs" count / row, never a dead process.
   Test: toMaxLen(input, Infinity) (it never ends) is handled; READ and the checker server finish all 6 libraries without dying.
P2 READ COVERS: READ makes a usable table (>= 8 rows, >= 4 good rows, accepted by the realiser) for >= 25 of the 27 FT1 functions,
   and for every one of the 8 fill-range functions that FT1's READ refused (other package / node built-in).
P3 GOOD ROWS: for >= 80% of all functions of the 6 libraries (a function with no table counts as a failure) the table has >= 50% good rows (calls that do not throw).
P4 DEPENDENCIES: the package concept (to-regex-range) and the node built-in concept (util.inspect) each have their own table with >= 50% good rows.
P5 SHARE: rebuilt share of MG1 on the 6 libraries > rebuilt share of the ft1like ablation on the same 6;
   AND rebuilt share of MG1 on the 3 FT1 libraries > FT1's 3/27 (11.1%).
P6 PROJECT GRAPH (mechanics, not result): the project-graph run works on the real READ items: callees are built first; for every caller with a rebuilt callee,
   the caller's realise run gets call candidates and finishes with 0 crashes. The number of programs that really use a call is REPORTED, not a line.
P7 RUST vs JS: every rebuilt function: 0 mismatches Rust vs real JS on >= 1000 fresh cases (inputs not used for building; hang inputs are left out and counted);
   the crate of each library compiles with RUSTFLAGS=-D warnings and cargo clippy -D warnings is clean (allows listed).
P8 CAN'T REASONS: every function that is not rebuilt has a plain reason; per library functions = rebuilt + can't.
P9 NO HAND-WRITTEN LIBRARY CODE: every rebuilt body is net + realiser output; hand-written = readers and drivers only.
Not a line: how many loops / recursion / Map / Set can'ts remain (counted and reported).
Domain note (always printed): "rebuilt" means equal to the real JS on the INPUT TYPES the READ inferred or probed, not on every JS value; types per function are in the table.
