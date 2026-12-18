# R4: much more REAL data + a new-repo test (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/twins.json (file split: 74.4% twins, 292 no-twin held-out concepts) and checked the split files; C: free 379 GB.)

## Summary
1. 63 more public libraries cloned read-only (73 repos total; hashes in tsmeasure/repos/VERSIONS.txt); 54 gave concept graphs.
2. 10,705 functions/classes found; 4,818 kept (target 5,000: 182 short); 6,393 concept nodes; 18,303 new statements (13,732 non-trivial).
3. 0.37% of statements refuted on a second fresh set (dropped); 15 of 26,487 table replays failed (13 nondeterministic concepts dropped).
4. TWO held-out splits: by file (3,744 / 808 graphs) and by WHOLE REPO (10 repos never seen: 4,077 / 475 graphs) = the "never seen this project" test.
5. TWINS: even with whole repos held out, 57% of held-out concepts have an exact twin in train (clamp, chunk, equality exist everywhere). Honest test sets = the no-twin lists (292 by file, 259 by repo).
6. Biggest remaining READ gap: `this` outside classes (1,033, rule probably too strict), async 261, functions returning functions returning functions 274.
7. Reader improvements: JS files, curried ramda-style definitions, per-file scopes (+566 functions).
8. fp-ts is ~1 in 5 new concepts (many near-copies): skew to watch.

## Files (model/real4/)
PASS_LINES.md, roots.js, split4.py, r2/ (reader; out/merged_*.json, stats2.json), out/ (split_file_*.json, split_repo_*.json, splits.json with no-twin lists, twins.json, per_repo.md).
