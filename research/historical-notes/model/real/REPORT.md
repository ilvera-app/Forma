# R1: REAL code -> concept graphs (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/stats.json and checked out/realcode_train.json (6.4 MB) and realcode_heldout.json (2.2 MB) exist.)

## Summary
1. Cloned read-only (owner yes): date-fns, ky, swr, trpc, zod + 5 more public libraries (es-toolkit, remeda, radash, change-case, just); hashes in tsmeasure/repos/VERSIONS.txt; nothing installed; only single functions run as black boxes.
2. 4,129 functions found; 1,022 kept (pure, runnable as black boxes); 3,107 skipped, every one with a reason.
3. Kept functions: 3,968 statements in the concept graphs (1,611 non-trivial); 0.5% refuted on a second fresh set (dropped).
4. Real call graph: 352 of 1,022 graphs have calls (540 call edges).
5. 74 of 1,022 (7.2%) fit the core set now and match the original exactly (table + 300 fresh inputs).
6. Train/held-out split by repo FILE: 807 / 215 graphs.
7. Top missing (kept but open): parameters typed any/union (375), optional/default parameters (326), dates (180), module-level constants (167), typeof (113).
8. Biggest reasons functions cannot even be READ as black boxes: classes / this (~1,500), class-typed parameters (465), callbacks (394), closures (203).
9. Pass lines mostly met (989 of the >= 1,000 have a mined statement: 11 short).
10. Limits: statements tested not proven; date statements weak (no day/month concepts); many near-duplicates (locales, compat variants).

## Files (model/real/)
PASS_LINES.md, extract.js, lift.js, bbmod.ts, probe.ts, run.ts, build.ts, out/ (realcode_train.json, realcode_heldout.json, stats.json, functions.jsonl).
`node extract.js`; `node run.ts`; `TZ=UTC node build.ts`.
