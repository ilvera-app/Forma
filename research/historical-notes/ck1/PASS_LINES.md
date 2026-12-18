# CK1 PASS_LINES (written 2026-11-25 BEFORE the re-run of the benchmark and before the checker was tested on the benchmark). Never changed after.
(Only the rb1 results, files and code were read before this file was written. ck1/ is a copy of rb1; rb1 is untouched.)

P1 WRONG 0 on the frozen benchmark: the same BENCH.md list (20 libraries, 181 functions, not changed). Every function counted "rebuilt" has 0 mismatches against the REAL JS on: the old fresh inputs AND the new strong check (aimed from the whole module + rich "any" domain + differential fuzzing).
P2 THE 3 KNOWN WRONG ONES are each shown refuted by the NEW checker, run on the OLD wrong program (fast-diff is_surrogate_pair_end, jsonpointer untilde, word-wrap trimEnd): a concrete input, the real output, the program output. If any one is not refuted, CK1 fails.
P3 HAND CHECK: every function counted rebuilt is read by hand (source vs program) and the result is printed. A single wrong one found by hand = CK1 fails and is reported as WRONG.
P4 The score is reported as it comes out (it may drop). No number is a target. "Partly" is not a result. A failure is never rounded into a pass.
P5 No hand-written library code: rebuilt bodies are net + realiser output as before. Only the checker (readers/drivers/scripts) is new.
P6 Every can't has one reason; total stays 181. New reason codes are allowed (for example "refuted by strong check") and listed.
P7 The checker never uses its own search to build the program; it only judges. The strong check is run on every candidate before it is accepted, not only at the end.
P8 Limits are listed honestly: what the strong check cannot reach (inputs outside the language: rich values the checker language cannot hold are shown to the real function and to the program as their closest image; Rust is only tested on inputs the Rust side can hold).
