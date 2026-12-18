# PR2: PR1 fixes merged into e2e + t4 helper build + first enum slice
Saved by main; totals verified in e2e/SUMMARY.md (run13) and SUMMARY_run12.md; kernel sha a109d06941d54fd4 unchanged.
OFFICIAL PROVEN: 46 (run11) -> 56 (run12) -> 57 (run13) of 181. Typed 72 -> 82. Gate pass 101 -> 110. Crates all build, 0 test fail.
Plant check on all 11 new: 49 + 6 plants; all caught except UNKNOWNs and 3 that are the same program (checked by reading). No false proof.
t4 helper build: +0 proven; the 7 now compile but hit deeper prover gaps (closure, dict table, Nul<str>, record with Vec, time limit).
Enum slice (Uni<num|str> return): +1 (tryParse). Assumption js_parse_int == JS parseInt, checked on 111,226 strings, 0 mismatch.
New trust items: pr2/TRUST_ADD.md. Next (proposal): enums in the t4 type step for the other 18 two-type functions.
