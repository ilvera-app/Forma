# R9: real classes with state, rebuilt and printed as Rust (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session read out/final_run*.json and hard_run3.json: a harder input set finds mismatches in a class that passed (e.g. date-fns#618: 8 of 3000).)

## Summary
1. 124 real state classes re-READ as black boxes; after every call the answer AND every observer are recorded.
2. Each class learned as step(state, args) -> (state, answer); search over a small JS-semantics vocabulary (NOT the general learned model).
3. Blind run: 15 of 124 rebuilt exactly (0 mismatches on fresh 50- and 200-call sequences, in python AND printed Rust). Later non-blind run: 20 of 124.
4. A harder digit test exposed 2 of the 20 as WRONG (MinuteParser, QuarterParser: wrong regex, inputs 24-59 never drawn). So 18 hold. Pass line (>= 25) FAIL.
5. Only 3 rebuilt classes really change state (Queue, ParseStatus, TRPCUntypedClient); the rest look constant from the outside surface.
6. Rust output compiles with 0 warnings, clippy clean; but fields are a dynamic JS value type, not typed Rust.
7. Not rebuilt: 61 zod message templates, date-fns parsers needing real Date objects, callback closures, iterators.
8. Lesson again: tests are only as strong as the input generator; aimed inputs must cover every value range a literal or regex could hide.
Files: model/r9/ (rec.ts, learn.py, print.py, crate_run*/, out/).
