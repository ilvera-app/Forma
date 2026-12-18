# AUTO1 progress (checkpoints)
## cp0 2026-12-10 ~01:40
Built: PASS_LINES.md (written first), kit.py (evaluators, judges, IR compose), solve.py (world, lessons, cached searches, library search), loop.py (teacher/solver/judge/curriculum, 9 arms). First test run main seed 1 running (cache_test.pkl).
Facts measured: int schema search smax 3 takes 5-17 s per family per op-set (2e8-5e8 candidates); flat search < 2 s; list search ~1 s. prefixmin not solvable by any lesson in the menu (shift fills 0, not the identity of min).
## cp1 2026-12-10 ~02:30
First full run (main, seed 1, 12 rounds): 105 families solved, 0 wrong in independent audit, teacher gave 11 lessons (one per round), library reuse 91% of solves in rounds 7-12 (by construction: composite families), library search 0.09 work vs scratch 2.6. Found cost worse than textbook on flat families because first-found program was taken (fixed: shortest first) and popc needs ARITH to reach cost 2 (teacher now probes headroom too).
Design changes after run 1: teacher 2 lessons/round; headroom probes; improver replaces program after lesson; reach check cheaper; NCOMP env var for fixed composite rate.
Launched 2 processes (runA, runB) with 9 arms x seeds 1-3 (+ seeds 4,5 for main/noteacher/random). Logs runA.log/runB.log, results runs/*.pkl, analysis: python analyze.py.
## cp2 2026-12-10 07:30 (session restarted at ~02:30; resumed)
Finished before restart: 16 runs (2 seeds for all arms except random and nolib). Relaunched in process A: random s2, nolib s2, then seed 3 (runA2.log).
New (coordinator): control for by-construction reuse = stream of families that are NOT compositions (hand-written unary + random programs), with tiers library-compose / scheme-transfer / scratch, measuring wall and CPU time per solve vs library size (nocomp.py, process B).
## cp3 2026-12-10 08:25 BUG FOUND AND FIXED
Late-run audits flagged "wrong" programs (invgray, rev, ...). Cause: kit.itab cached exhaustive tables by id(item); Python reuses ids after items are freed, so later runs in the same process read STALE tables of other items (false accepts and false rejects in the judge, false flags in the audit). First run of each process was clean. Fix: unique item serial (uid). All earlier grid runs (runs_old_contaminated/) and nocomp results (nc_old/) are void; judge entries stripped from the caches (searches kept). Re-running everything: process A grid (seeds 1,2), process B nocomp (4 runs) then the other grid arms.
## cp4 2026-12-10 10:25 final: REPORT.md written. Grid 18 runs clean (0 wrong), runs_fix main s1,s2 (flat fix) 22/23 at or below textbook, nocomp 4 streams, gcd/sort/calibration done. Bug with id() cache found and fixed (see REPORT 6.7).
