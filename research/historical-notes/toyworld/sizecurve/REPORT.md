# SIZE CURVE: does READ + REBUILD stay flat as the repo grows? (toy world, 2026-11-23)
(Written by a helper agent; saved by the main session because the helper could not write files.)

## Summary
1. YES in the toy world: from 10 to about 10,000 public functions, 100.00% exact at every size, 0 wrong, 0 visible "can't".
2. Tested 200 / 1,000 / 3,000 / 19,844 public functions (20 / 10 / 3 / 2 repos). Both independent checkers agree on every function. Builder saw only names + 256 numbers (old code moved away).
3. Checks per function go DOWN with size: 5.21 (10), 4.07 (100), 2.89 (1,000), 2.55 (10,000): bigger repos share more pieces.
4. Wall time per function does not grow: 83, 52, 36, 31 ms. Peak memory 141 MB at 10,000 (one process, 5.5 min).
5. One edit (400 sequential edits, all correct): median 5, 4, 4, 4 checks; median 4, 3, 3, 3 lines changed. 0 other lines changed of 49,561 compared, 0 dangling.
6. Sharp-fingerprint finding of the edit target (branching 8): 100% at every size; looks 3.0, 9.9, 19.0, 27.6 (grows with depth 3 to 6; brute force 10,000). 0 absent behaviours wrongly found. "Uses piece P" also 100% (49 looks at 10,000). Path-only update after edits equals full rebuild.
7. All 10 pass lines PASS (written before the final run).
8. HONEST CAVEAT: toy (add/if, 256-number wishes, random repos). Size does not make any single wish harder here, so flat accuracy is expected. It does NOT show real code stays flat: RepoMod-Bench's drop comes from things this toy lacks (long chains, state, outside world).

## Table (final run, data/summary.json)
| | 10 | 100 | 1,000 | 10,000 |
|---|---|---|---|---|
| repos / public functions | 20 / 200 | 10 / 1,000 | 3 / 3,000 | 2 / 19,844 |
| exact % (A and B) | 100.00 | 100.00 | 100.00 | 100.00 |
| wrong (A/B/builder) | 0/0/0 | 0/0/0 | 0/0/0 | 0/0/0 |
| visible "can't" | 0 | 0 | 0 | 0 |
| READ mismatches | 0 | 0 | 0 | 0 |
| checks per function | 5.21 | 4.07 | 2.89 | 2.55 |
| wall ms per function | 83 | 52 | 36 | 31 |
| peak memory MB | 37 | 39 | 46 | 141 |
| helper pieces per function | 1.85 | 1.48 | 1.11 | 1.08 |
| pieces used by 2+ functions | 4% | 21% | 19% | 16% |
| most-used piece: users | 5 | 12 | 46 | 555 |
| solved by k=1/2/4/8 | 199/1/0/0 | 1000/0/0/0 | 2999/1/0/0 | 19829/11/4/0 |
| edits n / correct / can't | 100/100/0 | 200/200/0 | 60/60/0 | 40/40/0 |
| edit checks median/mean/p90/max | 5/5.1/7/14 | 4/5.0/7/11 | 4/4.1/4/6 | 4/4.6/6/12 |
| edit lines changed median/mean | 4/4.3 | 3/3.4 | 3/3.1 | 3/6.7 |
| other lines changed | 0 of 306 | 0 of 2,046 | 0 of 6,216 | 0 of 40,993 |
| edit wall ms (mean) | 57 | 64 | 94 | 442 |
| tree depth | 3 | 4 | 5 | 6 |
| find target found % / looks / brute | 100 / 3.0 / 10 | 100 / 9.9 / 100 | 100 / 19.0 / 1,000 | 100 / 27.6 / 10,000 |
| "uses piece P" found / looks / true users | 100 / 3 / 1.0 | 100 / 11 / 1.4 | 100 / 27 / 2.1 | 100 / 49 / 2.5 |
(10,000 size: generator made 9,911 and 9,933 functions; a few slots found no new unique behaviour in 400 tries.)

## Examples (s10000 repo 0)
1. api.f10 old `lib.bdm(y, helpers.eex((y + y), y), x)`; new `n_9c7d0eca = (if (add y y) n_dedfd653 3)`, `n_dedfd653 = (add (add y y) (add y y))` (4y).
2. api.f5000 old `(if (x + y) then helpers.atb(x, helpers.k(y, x)) else 1)`; new `(if (add x y) n_9905005e 1)`, `n_9905005e = (add (add x 3) 3)`.
3. api.f9000 new uses the same shared piece n_dedfd653 (4y) as api.f10: built once.

## Limits
- Toy; each wish is a small piece; size does not make single wishes harder.
- Splitter trained once on small wishes, not retrained.
- Lower checks at large size partly from how the generator makes bigger repos (helpers reuse); not a law.
- "Alone" comparison (40-sample per repo) noisy: 15.6, 12.7, 6.5, 32.2 checks/function.
- Edit wall time grows (57 -> 442 ms) because the edit step snapshots all lines and rebuilds the reuse index; checks and lines changed do not grow. Incremental index = proposal.
- Finder used plain folder grouping; finding exact behaviours is easy with 256-number contracts.
- Planner speed-ups (hash lookup, pushing "solved" up) are new in builder_sc.py; results checked independently.
- Memory from Windows PeakWorkingSetSize, not cross-checked.

## Files and re-run (toyworld/sizecurve/)
PASS_LINES.md, gen_big.ts, builder_sc.py, verify_sc.ts, finder.py, report.py, examples.ts, run.sh, final_run_log.txt, data/ (summary.json, new_<tag>/, verify_<tag>.json, old/), about 78 MB.
`sh toyworld/sizecurve/run.sh final` (about 25 min); `sh toyworld/sizecurve/run.sh dev`; `node toyworld/sizecurve/examples.ts s10000 0 api.f10 api.f5000 api.f9000`.
