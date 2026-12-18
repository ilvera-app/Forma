# E2E: the migration inside the AI loop (2026-11-27)
(Written by a helper agent; saved by the main session. Main session checked SUMMARY.md totals, the 1,690-row decision log, and built + tested the tinyduration crate: 1 test passed.)
## Summary
1. One concept graph per library; parallel rounds; a policy picks the next skill per concept (lift, record, intent, flag_bug, type, print, replay, prove, build, gate, report); results feed back into the graph.
2. Policy = hand rule rule-v1 for now; 1,690 (state, decision, outcome) rows logged for a learned policy.
3. All 20 libraries, 181 functions: 133 exact (translator, replay vs locked recordings), 47 typed, 14 PROVEN, 77 pass the full gate, 17 real bugs found in the originals (not fixed; awaiting the owner), 8 refuted, 21 not migrated, 25 unresolved.
4. All 20 crates build and are rustfmt clean; clippy dirty for 38 functions; translator Rust often over the 3x size cap.
5. Honest: the strict locked replay gives 133, not t2's claimed 167 (biggest drop suncalc).
Files: e2e/ (mind.py, SUMMARY.md, training/decisions.jsonl, out/<lib>/MIGRATION_REPORT.md + crate/).
