# PROJ4 pass lines (written 2026-12-10 16:40, BEFORE fetching any new data and before running anything)

## 0. Freeze
PROJ3's final (v2) code was copied unchanged from proj3/ into proj4/ at 16:38. sha256 (full list in FROZEN.sha256):
| file | sha256 (first 16) | what |
|---|---|---|
| check.py | 93d5bceead1f45c1 | v2 check rules D1-D9 (P3=2) |
| wish3.py | 2b1fc4964e127384 | rule + guard + search driver (run(), guard(), rises()) |
| search.js | 92d9e75b02368b60 | edit library (14 edit kinds) |
| pipe.js | 837ec35aa1822d23 | worker: read / real / edit / search modes |
| pipeP.js | 806a76382ac54e3d | worker copy with the pattern-set apply mode (fix pool) |
| prop.py | 0a861d2ef7529a18 | fix-once-apply-everywhere logic |
| common.py | 3958d14b1e50b6c4 | helpers (only the data paths are redirected by the proj4 drivers, see below) |
| lift.js / ireval.js / norm.js / emit.js / box.js / rx.js / shapes.js / title.json | see FROZEN.sha256 | reader, IR evaluator, emitter |
| out/adv.json, out/fresh_inputs.json | 11574c2c31c7a9c1 / 487c2ba0f69851c6 | the same 2,486 inputs as PROJ3 |
| pool/fixes.jsonl | a9d0ed3d7c9bc654 | PROJ3's fix pool (135 accepted search edits) |
| g2tools/dump_g2.js, verify.js, box.js, closure.js | see FROZEN.sha256 | g2's unit builder (same as the store was built with) |

The proj4 drivers (new files) only import these and redirect WHERE data is read from (new units folder, new read results). They do not change rules, edits, search, guard or specs. If a bug is found: write it down, finish the frozen run, fix it only in a separate labelled run.

## 1. New data (fixed rule, written now)
- Candidates: npm registry search API `https://registry.npmjs.org/-/v1/search?text=<term>&size=250&from=<0|250>`, terms (fixed): `string utils`, `string utility`, `text utils`, `string manipulation`, `text manipulation`, `case convert`, `string helpers`, `text transform`. Union of names.
- Drop: every package name in the store (data.pkl package list, includes the 313 in proj2/out/scale.jsonl), every name in g2/seen_pkgs.txt (packages the store builder already tried), and names matching g2's BAD pattern (platform/binding/@types/babel/eslint/webpack/cli...).
- Order: sorted names, then `random.Random(4040).shuffle`. Process in that order (fetch latest + dependencies up to depth 3, g2 method, each package in its own folder), build units with g2's own tools (dump_g2.js, closure.js, verify.js; all under node --permission).
- A package QUALIFIES if it gives >= 5 verified units (exported functions). Stop at 150 qualifying packages, or 60 minutes of fetching, whichever first. Report how many were tried.
- I do not look at the code before the pick. Leak check (reported, not used to drop): new functions whose behaviour fingerprint on the 1,863 g2 probes equals a store function's.

## 2. Frozen pipeline on the new packages
read (frozen pipe.js read + real) -> checks (frozen check.py v2) -> wish runs -> fix pool -> verify -> emit JS.
Wish runs chosen like PROJ2 chose them (that is where PROJ3's 219 runs came from): a wish runs on a package if its v2 check has hits on exact functions; W3 needs a shared word helper (PROJ2 name rule) else skipped; skipped if no eligible functions. Each run = frozen wish3.run(): PROJ2 rule + guard, then search on leftover functions.

## 3. Pass lines
| id | line | pass if |
|---|---|---|
| H1 | precision: random sample of 60 behaviour reports (D1,D2,D3,D4,D7,D8,D9) of the held-out packages, seed 5005 (fixed now), sorted by (pkg, det, fn) before drawing; hand-labelled bug / style / false alarm with PROJ3's label rule | bug >= 60% (>= 36 of 60) |
| H2 | wish goal reached (wish target 0 hits) in runs with target hits, rule + search | >= 70% |
| H3 | rule only, same runs | reported (with H2) |
| H4 | unintended changes (outside A) in accepted final edits | 0 |
| H5 | guard rises in accepted final edits | 0 |
| H6 | emitted JS == edited IR on accepted search edits | 100% |
| H7 | transfer: held-out functions with target hits fixed (to 0) by PROJ3's fix pool alone (frozen apply mode, same spec + guard), no new search | reported (count and %) |
| H8 | time per package: read+check, and wish runs | reported (median, max) |
| H9 | packages processed | >= 100 qualifying packages |

Comparison with PROJ3's tuned numbers (65% precision, 76% goal reached) will be written next to the results.

## 4. Extra run (only after section 3 results are written down; labelled EXTRA, not part of the held-out test)
(a) chain: run W3 on the output of W4 (W4's final code as the start). (b) group bug reports by cause (same edit kind / fix kind, or same witness pattern) and report how many distinct problems the reports are.

## Rules
Third-party code only under node --permission (read-only, no child processes, cleared env, no network). BelowNormal priority, at most 2 processes of mine. Disk C above 20 GB. proj2/ proj3/ not changed. Never round a fail into a pass.
