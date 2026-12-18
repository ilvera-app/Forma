# LW1: a concept language as wide as real code (2026-11-25)
(Written by a helper agent; saved by the main session. Main session read out/funcs.json: 181 functions, all status "pass" (e.g. trimEnd 400 samples, 0 mismatches).)
## Summary
1. Census of the 20 frozen libraries: old language could express at most 49 of 181 functions.
2. New language + evaluator (lw1/ts/lw1.mjs): regex, string building, objects, closures, try/throw, general loops with break/labels/switch, bit ops, Math/JSON/Date, destructuring, spread, optional chaining.
3. All 181 functions LIFTED from source (lw1/ts/lift.mjs) and equal to real node on 71,942 inputs (0 mismatches); 128 construct cases 0 mismatches; planted bugs caught 92.9%.
4. Rust: 21 of 181 printed, compiled, matched node; 160 not printable (typeof on params, objects, var without init, libm last-bit, regex, try/catch).
5. HONEST NOTE (main session): the lifter is a hand-written translator (JS constructs 1:1 into concept terms). It gives a faithful starting graph for migration, but it is NOT intelligence; the AI's job is above it: understand, simplify, restructure, prove, and print well.
Files: lw1/ (LANGUAGE.md, ts/, out/, run_all.sh).
