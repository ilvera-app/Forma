time: 2026-11-25T19:37:14.823Z
source: agent-ab70f9edbcf369e38.jsonl
(helper output, saved verbatim; not owner text)

## Summary (ZS1 report; main saves as zs1/REPORT.md)
1. Built held-out project sets: long300 (4 projects, seeds 511-514, ~850 concepts each) and long1000 (2 projects, seeds 611-612, ~2,850 concepts each). Same generator (genRepo) as long30/long100. New seeds, never used in training.
2. Ran the e155 learned-only stack (+ALPHAPOOL, XDL, XCLEAN, XBAN, 2 counterexample "restart" rounds). Only 1 of the 4 long300 projects (s511) and 1 of the 2 long1000 projects (s611) were run, because each run is slow and memory was tight. Sample sizes at 300 and 1000 are therefore 1 project each. That is thin.
3. Accuracy is NOT flat. With restart: long30 96.2%, long100 90.0%, long300 83.7% (1 project). WRONG is 0 everywhere, in every run.
4. long1000 has no restart run. First pass only: 71.2% right. WRONG 0.
5. Rounds grow slowly, as hoped: R_last 7.9 (long30), 12.0 (long100), 12 (long300), 15 (long1000). That is about 2x for 33x size.
6. Each round refines many concepts in parallel. The mean per round goes 11.7 (long30), 24.3 (long100), 62 (long300), 242 (long1000), and the biggest round is about 1,000 concepts.
7. Time per root grows clearly faster than linear: 2.4 s, 5.1 s, 9.8 s per root (long30, long100, long300, all with restart). long1000 first pass alone is 1.7 s per root, but restart adds 2 more passes.
8. Where big projects lose: (a) decoder budget. DECMAX=200 and HMAX=80 are fixed per project, so at long1000 the decoder got only 280 calls for about 1,100 open concepts. (b) Fragile exact leaves from the XDL step. 165 built roots failed their own check at long1000. (c) Cascade: a root fails because a callee is not built. 21 of 49 losses at long300, 3 of 40 at long100, 0 at long30.
9. ONE fix tried: scale the budget with size (DECMAX 800 / HMAX 300 at long300, DECMAX 1000 / HMAX 300 at long1000, instead of 200 / 80). It helps the first pass: long300 198 -> 220 right, long1000 712 -> 766 right, WRONG 0. After restart at long300 it gives no gain: 248 vs 251, and 34% more time. So the fix does not keep accuracy flat.
10. PASS_LINES: P1 failed, P2 passed, P3 passed, P4 failed, P5 partly checkable, P6 failed (details below). Not rounded up.

## Table: accuracy vs size (e155 stack, restart = 2 counterexample rounds)
| size | projects run | roots | right | right % | WRONG | R_last (mean) | concepts/round (mean) | wall s/root |
|---|---|---|---|---|---|---|---|---|
| long30 | 7 of 14 | 210 | 202 | 96.2 | 0 | 7.9 | 11.7 | 2.4 |
| long100 | 4 of 7 | 400 | 360 | 90.0 | 0 | 12.0 | 24.3 | 5.1 |
| long300 | 1 of 4 (s511) | 300 | 251 | 83.7 | 0 | 12 | 62 | 9.8 |
| long1000 | 1 of 2 (s611), NO restart | 1000 | 712 | 71.2 | 0 | 15 | 242 | 1.7 (first pass only) |

Per project, long30: 30/28/30/30/25/29/30 of 30. Long100: 92/96/95/77 of 100 (matches E155's 360). The one long300 project took 49 min wall with restart (long300 first pass about 12 min).

## Table: first pass vs budget fix (no restart unless stated)
| set | base right | fix right | WRONG | wall base | wall fix |
|---|---|---|---|---|---|
| long300 s511 first pass | 198 (66.0%) | 220 (73.3%) | 0 | about 12 min | 22 min |
| long300 s511 after 2 restarts | 251 (83.7%) | 248 (82.7%) | 0 | 49 min | 65 min |
| long1000 s611 first pass | 712 (71.2%) | 766 (76.6%) | 0 | 28 min | 56 min |

The long300 first-pass baseline of 198 is read from the cex log line of the baseline run. It is not stored separately.

Loss classes (not-right roots):
- long30 (8 not right): 8 open concepts.
- long100 (40 not right): 36 open, 3 cascade, 1 own-check.
- long300 baseline after restart (49 not right): 26 open, 21 cascade, 2 own-check.
- long1000 baseline first pass (288 not right): 117 open, 165 own-check, 6 cascade.

## PASS_LINES results (zs1/PASS_LINES.md, written before the runs, never changed)
- P1 accuracy flat (long300 and long1000 each within 5 points of long30): FAILED. long300 is 12.5 points below long30. long1000 first pass is 25 points below long30's final. Note that long1000 has no restart, so it is not like-for-like. First-pass numbers for long30 and long100 were NOT measured, so a like-for-like first-pass comparison across all four sizes is missing.
- P2 WRONG 0 at every size: PASSED, in every run.
- P3 rounds sub-linear (long1000 R_last <= 3x long30): PASSED. 15 vs 7.9 is 1.9x.
- P4 time per root at long1000 <= 3x long30: NOT measurable like-for-like. Restart at long1000 was not run. With restart, time per root already rises 4x from long30 to long300 (2.4 s -> 9.8 s). Treated as FAILED, not rounded up.
- P5 concepts per round larger at long1000 than long30: PASSED (242 vs 11.7). The "no fixed cap blocks it" half FAILED: the DECMAX/HMAX caps do block it.
- P6 fix keeps WRONG 0 and does not lower right share: WRONG 0 kept, but no gain after restart (-3 roots at long300). Counted as FAILED, not a pass.

## Findings and limits
- Loss at large size is mostly open concepts and fragile leaves, not rounds. The restart rounds recover much of it: long300 198 -> 251.
- The budget fix is a first-pass gain only. At long300 restart closes the gap by itself.
- Cascade share grows with size: 0, 7%, 43% of losses at long30, long100, long300.
- Sample sizes at 300 and 1000 are 1 project each. Project-to-project spread at long100 is 77 to 96. A single long300 or long1000 project cannot show a trend within a few points.
- Not run:
  - long1000 with restart, baseline stack.
  - long1000 s612 and long300 s512-s514.
  - First-pass baselines for long30 and long100. My last launch was blocked by the permission check, and the main session had also asked for one job at a time because RAM was critical.
- The r10 "restart" (bt1 ctlRacc, a different net) was not used. "Restart" in this report means the e155 counterexample rounds (CEXROUND=2).
- Node server memory was about 3.5 GB at long300. Free RAM stayed above 8 GB while the jobs ran.
- A long300 baseline run was killed by me after project 1 (my own PIDs) to free the slot for the fix test.
- Wall times include other jobs on the PC, so they are rough.

## Files (C:\Users\ilver\Desktop\AI\zs1\)
- PASS_LINES.md
- gen/gen_big.ts (set builder)
- data/long300_heldout.json, data/long1000_heldout.json
- run14.py (adds the long300 and long1000 sets), dec.py (adds a `capped` counter), ts/ (imports fixed to the zs1 paths)
- fl6.sh, l15x6.sh (CEXROUND and the 4th argument can be set by env)
- summ_zs1.py (summary table)
- out/a30.jsonl, out/a100.jsonl, out/a300_base_s511.jsonl, out/k1000_pass1_base.jsonl, out/fix511_pass1.jsonl, out/fix511r.jsonl, out/fix1000.jsonl (plus .log, .cut, .xlog)

## Re-run
From zs1, with OMP_NUM_THREADS=2 and Idle priority (run2.sh sets both). Run one job at a time.
- `bash l15x6.sh TAG long30 2`
- `bash l15x6.sh TAG long100 2`
- `bash l15x6.sh TAG long300 1 1`
- `CEXROUND=0 bash l15x6.sh TAG long1000 1 1`
- Fix runs: add `DECMAX=800 HMAX=300` (long300) or `DECMAX=1000 HMAX=300` (long1000).
- Summarise with `python summ_zs1.py out/<tag>.jsonl`.
- Rebuild the sets with `NODE_PATH=C:/Users/ilver/Desktop/AI/tsmeasure/tools/node_modules node gen/gen_big.ts long300|long1000`.
