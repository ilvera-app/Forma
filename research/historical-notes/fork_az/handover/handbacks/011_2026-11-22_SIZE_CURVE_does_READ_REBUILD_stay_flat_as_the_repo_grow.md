time: 2026-11-22T23:55:14.877Z
source: agent-a81a3188ebf1e44d3.jsonl
(helper output, saved verbatim; not owner text)

# SIZE CURVE: does READ + REBUILD stay flat as the repo grows? (toyworld/sizecurve/, final run, seed 4242+)

## Summary (10 lines)
1. YES in the toy world. From 10 to about 10,000 public functions: 100.00% exact at every size, 0 wrong, 0 visible "can't".
2. Tested 200 / 1,000 / 3,000 / 19,844 public functions (20 / 10 / 3 / 2 repos). Both independent checkers (direct interpreter and inline plus core.ts) agree on every function. The builder saw only names plus 256 numbers (old code moved away).
3. Checks per function go DOWN with size: 5.21 (10), 4.07 (100), 2.89 (1,000), 2.55 (10,000). Bigger repos share more pieces.
4. Wall time per function does not grow: 83, 52, 36 and 31 ms. Peak memory 141 MB at 10,000 (about 10,000 functions per repo, one process, 5.5 min).
5. One edit (400 sequential edits, all correct): median 5, 4, 4, 4 checks; median 4, 3, 3, 3 lines changed. 0 other lines changed out of 49,561 compared, 0 dangling, all other functions still exact.
6. Sharp-fingerprint finding of the edit target (tree branching 8): 100% found at every size. Looks 3.0, 9.9, 19.0, 27.6 (grows with depth 3 to 6; brute force reads 10,000). 0 absent behaviours wrongly found. "Every function that uses piece P" also 100% (49 looks at 10,000). After the edits the path-only update equals a full rebuild, 100% found.
7. All 10 pass lines PASS (PASS_LINES.md was written before the final run and not changed).
8. Honest caveat: this is the toy (add/if only, 256-number wishes, random repos). Not real code.
9. Hand-built generator note: bigger repos have median 16 inlined parts per function (vs 14 in rebuild); same 10-30 range.
10. Whole run about 25 min wall.

## Table (final run; from data/summary.json, `python report.py`)
| | 10 | 100 | 1,000 | 10,000 |
|---|---|---|---|---|
| repos / public functions | 20 / 200 | 10 / 1,000 | 3 / 3,000 | 2 / 19,844 (9,911 and 9,933) |
| exact % (A and B) | 100.00 | 100.00 | 100.00 | 100.00 |
| wrong (A/B/builder) | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| visible "can't" | 0 | 0 | 0 | 0 |
| READ mismatches (wish vs old) | 0 | 0 | 0 | 0 |
| checks per function (whole repo) | 5.21 | 4.07 | 2.89 | 2.55 |
| wall ms per function | 83 | 52 | 36 | 31 |
| peak memory MB | 37 | 39 | 46 | 141 |
| helper pieces per function | 1.85 | 1.48 | 1.11 | 1.08 |
| pieces used by 2+ functions (%) | 4 | 21 | 19 | 16 |
| most-used piece: number of users | 5 | 12 | 46 | 555 |
| solved by k=1/2/4/8 | 199/1/0/0 | 1000/0/0/0 | 2999/1/0/0 | 19829/11/4/0 |
| edits: n / correct / can't | 100/100/0 | 200/200/0 | 60/60/0 | 40/40/0 |
| edit checks median/mean/p90/max | 5/5.1/7/14 | 4/5.0/7/11 | 4/4.1/4/6 | 4/4.6/6/12 |
| edit lines changed median/mean | 4/4.3 | 3/3.4 | 3/3.1 | 3/6.7 |
| other lines changed | 0 of 306 | 0 of 2,046 | 0 of 6,216 | 0 of 40,993 |
| dangling refs / wrong after edits | 0/0 | 0/0 | 0/0 | 0/0 |
| edit wall ms (mean, includes bookkeeping) | 57 | 64 | 94 | 442 |
| tree depth | 3 | 4 | 5 | 6 |
| find target: found % | 100 | 100 | 100 | 100 |
| find target: looks (mean) / brute force | 3.0 / 10 | 9.9 / 100 | 19.0 / 1,000 | 27.6 / 10,000 |
| exact checks per find | 6.8 | 7.9 | 8.3 | 8.2 |
| "uses piece P": found % / looks / true users | 100 / 3 / 1.0 | 100 / 11 / 1.4 | 100 / 27 / 2.1 | 100 / 49 / 2.5 |
| absent behaviour wrongly found | 0 | 0 | 0 | 0 |
| after edits: found % / path update == rebuild | 100 / yes | 100 / yes | 100 / yes | 100 / yes |

Note on 10,000: the generator made 9,911 and 9,933 functions (not 10,000): a few slots could not get a new unique behaviour in 400 tries; that is counted correctly.

## Pass lines
All PASS: 1 exact rate within 1 point (100.00 to 100.00); 2 wrong 0; 3 can't 0% to 0%; 4 checks/function 5.21 to 2.55 (limit 2x); 5 READ 0; 6 edits correct, 0 other lines changed, 0 dangling; 6b edit checks 5 to 4, lines 4 to 3; 7 finder 100%, 0 wrong, looks 27.6 (0.28% of brute force; limit 5%); 8 ms/function 83 to 31, memory 141 MB; 9 no old names; 10 under 60 min.

## 3 real examples from the biggest repo (s10000, repo 0; examples.ts)
1. api.f10. Old: `lib.bdm(y, helpers.eex((y + y), y), x)`. New: `api.f10 = n_9c7d0eca`, `n_9c7d0eca = (if (add y y) n_dedfd653 3)`, `n_dedfd653 = (add (add y y) (add y y))` (= 4y).
2. api.f5000. Old: `(if (x + y) then helpers.atb(x, helpers.k(y, x)) else 1)`. New: `n_3f994bba = (if (add x y) n_9905005e 1)`, `n_9905005e = (add (add x 3) 3)`. Hand check x=0,y=0: old goes to else = 1; new goes to 1. (Other cells checked by both checkers.)
3. api.f9000. Old: `(if y then (1 + y) else helpers.bmt((x + x), 0))`. New: `(if (if y 1 y) (add y 1) n_4f09000b)`, `n_4f09000b = (add (if x x 2) n_ea283d25)`, `n_ea283d25 = (add (add x y) n_dedfd653)`. Piece n_dedfd653 (4y) is the same one used by api.f10 above: whole-repo sharing, built once.

## TESTED vs PROPOSAL
- TESTED: everything above (toy language, trained splitter reused unchanged, whole-repo planning, sequential edits, sharp fingerprints over the rebuilt functions).
- PROPOSAL: nothing new. The claim "accuracy stays flat with size" holds only for this toy.

## Limits (plain)
- Toy: add/if only, no state, 256-number wishes, random repos. Each wish is a small piece. The size does not make any single wish harder; the repo is just many wishes. So flat accuracy is what we expect here. It does NOT show real code (long chains, state, outside world) stays flat. Honest answer: RepoMod-Bench's drop comes from things this toy does not have.
- The splitter was trained once on small wishes; I did not retrain. Not a limit of size.
- Checks per function are lower at large size because more pieces exist to reuse. Part of that is how the generator makes bigger repos (helpers about 45% of public count, helpers may call recent helpers). Do not read it as a guaranteed law.
- "Alone" comparison (each function by itself, 40-sample per repo) is noisy and not like-for-like: 15.6, 12.7, 6.5, 32.2 checks/function. The 32 at 10,000 comes from a few hard wishes in a 40-function sample. Use it only as "alone is much more than whole", not as a curve.
- Edit wall time grows with size (57 ms to 442 ms) because my edit step snapshots all lines and rebuilds the reuse index for the whole repo. The number of checks and lines changed does not grow. An incremental index would remove that (proposal, not done).
- Sharp-fingerprint finding was tested with plain folder grouping (functions in repo order), with the rebuilt functions' behaviours. Finding exact behaviours is easy in the toy (256-number contracts). Exact checks per find about 8 because the last group of 8 functions is compared whole.
- Speed-ups to the planner (hash lookup of built pieces, pushing "solved" up to parents) are my changes (builder_sc.py); the check counting is the same way as rebuild/builder.py, but pieces found live in the same round, so not byte-identical to the old planner. Results are exact-checked independently anyway.
- Peak memory numbers (37 to 141 MB) are from Windows PeakWorkingSetSize of one builder process. Plausibly small but I did not cross-check them.
- Verified on dev set first (seed 1: dev10, dev1000, dev10000), only to debug.

## Files (all in C:\Users\ilver\Desktop\AI\toyworld\sizecurve\)
PASS_LINES.md (written before the final run), gen_big.ts, builder_sc.py, verify_sc.ts, finder.py, report.py, examples.ts, run.sh, final_run_log.txt (full output with table and PASS lines), data/summary.json, data/new_<tag>/ (repo_<id>.txt, repo_<id>_edit.txt, result_*.json, finder_result_*.json), data/verify_<tag>.json, data/old/ (old code, restored after the run). Data about 78 MB. REPORT.md not written (this message is the report). The dev files (dev10, dev1000, dev10000, d-prefixed) are leftovers from debugging.

## Re-run
`sh toyworld/sizecurve/run.sh final` (about 25 min: generates, hides old code, builds 6 repos in parallel, verifies with both checkers, runs the finder, prints the table). Small test: `sh toyworld/sizecurve/run.sh dev`. Examples: `node toyworld/sizecurve/examples.ts s10000 0 api.f10 api.f5000 api.f9000`.

