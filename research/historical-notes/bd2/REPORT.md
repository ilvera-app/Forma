# BD2: real, test-verified JS bugs mined from git history (pilot)
Saved by main; counts verified from out/bugs.jsonl; 3 random clean rows read by main (range-parser, flat, strip-json-comments): real bugs.
50 repos, 1648 candidates, 669 tried. Verified 388, strict 338, CLEAN 256 (16x our old 16).
Hand check of 20: 13 real bugs, 7 features; clean filter kept 12/13 bugs, dropped all 7 features.
Clean kinds (diff rule, ~10/13 right): other 67, regex 63, missing check 57, wrong condition 35, wrong API 32, ordering 2.
Cost ~10.5 s per tried commit; 117 machine-minutes total.
Projection (proposal): 1000 repos ~5k-12k clean bugs (~4 machine-days); 10000 repos ~120k.
Losses: 235 fail at the fix commit (old tools make/grunt/babel/nodeunit, coverage gates, Node 24 imports).
Files: out/bugs.jsonl, out/summary.md, per_repo/.
