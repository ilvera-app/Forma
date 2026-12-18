# R8 PASS LINES (written BEFORE the final runs; never changed)

Goal: RUST is the one test output language. Parts: jsrt (Rust runtime, std only), printer (core program -> typed Rust), checker (original JS in node vs compiled Rust, bit-exact).
Suites: S1 = real1 (175 built real functions, numbers/booleans), S2 = R6 (6 built real functions: numbers, strings, lists), S3 = m16c sample of >= 300 toy functions
(the loop's built-and-judged-right functions; the loop did NOT save the built programs, so the printed program is the graph's true program of that function; said in the report),
S4 = R7 primitives (the 56 typed variants of prims.mjs, using R7's case files out/cases read-only; the 3 Object ones (o_*) need dynamic records and are listed as NOT covered unless I cover them).

Lines:
L1. COMPILE: 100% of the functions the printer prints compile in rustc 1.95 (release) with 0 errors and 0 warnings (generated crates built with -D warnings).
    A function the printer cannot print is counted as "not printed" and listed with a reason; S1 and S2 need 100% of their built functions printed; S3 needs >= 300 printed.
L2. EQUAL: 0 mismatches between the original JavaScript (node) and the compiled Rust, bit-exact (numbers by IEEE bits incl. -0, NaN; strings by UTF-16 units incl. lone
    surrogates; lists; records), on >= 3,000 distinct inputs per function (aimed + random), of which >= 800 aimed. A function with fewer distinct inputs possible
    (no parameters / only booleans) is checked on ALL of them; each such case is listed. A Rust panic or timeout counts as a mismatch.
L3. RUNTIME OPS: every jsrt operation (core: + - * / % neg floor < <= == and string/list/record ops; plus every R7 primitive variant) is tested against node on
    >= 2,000 AIMED inputs and >= 4,000 RANDOM inputs (R7 case files; core ops: own generator), 0 differences on the FINAL run. An operation with a difference is FIXED and
    re-run, or it is reported as a FAILED op (L3 then FAILS; it is never rounded). If an op's aimed pool is smaller than 2,000 it is listed and topped up with random to 6,000 total.
    Report how many ops differed at the first run.
L4. REAL TYPES: generated Rust uses real types (f64, bool, Text, Vec<T>, structs, Option, Result): scan prints 0 hits for `dyn`, `Any`, `unsafe`, `transmute`, `as any`, and
    every function signature has no placeholder type. Failure is Result (or panic never): jsrt throwing prims return Result; undefined returns Option.
L5. MUST-FAIL CONTROL: >= 30 planted wrong Rust programs (e.g. + -> -, floor -> trunc, drop a -0 rule, off-by-one slice, wrong compare) each compiled and run through the same checker:
    >= 90% caught. Shown with the numbers.
L6. COVERAGE TABLE: for each suite: functions found / printed / compiled / checked / mismatching, with reasons for every unprinted one. All numbers from scripts; 3 examples looked at.
L7. Black box: the printer reads only the core program (not the original source text); the checker may call the original. Scan prints 0 hits for imports of original source in printer files.
L8. At most 2 processes at once (cargo -j 2, OMP_NUM_THREADS=2); all of mine stopped before the final reply; nothing outside model/r8 changed (r1..r7, real1, m16c only read).
L9. Report: "## Summary" 10 plain lines, tables, 3 examples (original JS vs generated Rust), limits, files, re-run.
Words: PASS only if met as written; otherwise FAIL. No "partly".
