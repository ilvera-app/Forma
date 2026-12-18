# MG1: closing the first migration gaps (2026-11-25)
(Written by a helper agent; saved by the main session.)

## Summary
1. Time limit (250 ms per real call): works; never-ending calls become "hang" rows, no crash.
2. READ follows dependencies (other packages, node built-ins) as black boxes: 7 of 8 blocked fill-range functions now have tables.
3. Typed READ (parameter types inferred from use, good typed inputs first): usable tables 17 -> 26 of 27; 34 of 35 tables have >= 50% good rows.
4. Rebuilt: 4 of 35 on 6 libraries (FT1 libraries 3 -> 4 of 27; +invalidRange). 0 mismatches on fresh cases.
5. One WRONG caught by hand and demoted (stringify): the check is weak for object fields.
6. Project graph on real items runs but no program used a call yet.
7. Remaining can'ts: loops 18 of 31, string building / coercion 4, closures 3, recursion 2, regex/Error objects.
Files: mg1/ (ts/read.ts, ts/m1srv.ts, lib/, out/table_mg1.json, crates/fill_range).
