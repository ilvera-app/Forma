# FT1: first full migration test (2026-11-25)
(Written by a helper agent; saved by the main session. Main session read out/table.json and the crate folder.)

## Summary
1. 3 held-out real libraries end to end (string-similarity, fill-range, dequal): 27 functions incl. helpers.
2. RESULT: 3 of 27 rebuilt exactly (11%), all tiny type tests in fill-range; 0 proven; 0 mismatches Rust vs real JS on 8,001 fresh cases; the fill-range crate compiles clean.
3. GAPS (ranked): (1) READ cannot follow other packages / node built-ins (8 functions incl. the public `fill`); (2) the model's language has no loops, recursion, Map/Set iteration, string building (~12, incl. all of dequal); (3) READ tables for "any" inputs are mostly throw rows (needs typed READ: infer parameter types, aimed good inputs); (4) missing ops: +x coercion, field read on "any", closures returning functions; (5) the checker needs a time limit (a never-ending function killed it); (6) no proof of "program = JS function" (needs a formal statement of the JS source).
4. The project-graph stack (callers use rebuilt callees) could not run on real READ items yet.
Files: ft1/ (PASS_LINES.md, out/table.json, crates/fill_range/, run_all.sh).
