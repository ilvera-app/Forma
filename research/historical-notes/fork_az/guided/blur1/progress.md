# BLUR1 progress (checkpoint 1, 08:05)
Folder: fork_az/guided/blur1 (own code: core.h synth.h e1b.cpp fwd.cpp chain.cpp casesplit.cpp; l2/ = copy of loop2 files for the E2 test). Pass lines: PASS_LINES.md (written first).
Machine: C++ (g++ AVX2, 64 examples per vector, 8-bit world, exact check = all 65,536 inputs). 1-2 processes, BelowNormal.
## Results so far
- E1a FORWARD abstraction with holes (known-bits / interval / both): SOUND (15,000,000 random checks, 0 violations; a planted bug is caught: 5,100 violations per 100,000). Pruned solution set equals the unpruned set (smear 58=58, invgray 26=26 at 3 ops).
  But it prunes only ~2x of the search nodes (straight-line 2.0x at 3 ops, 2.2x at 4 ops; loop 1.6x-1.9x) and is 20-100x SLOWER in wall time (abstract evaluation costs far more than a plain run). Line (>=10x fewer, growing) FAIL.
- E1b BACKWARD blur (requirement = value + don't-care mask pushed down, bank lookup by bit-planes): running; see e1b_s1.log (old / blur / exact-only).
- E2 small widths first: FAIL (small-first is 1.4-1.5x SLOWER than random order; e2.log).
- E3 chains: given-split runs; found-split runs in progress (chain_*.log).
- E4 case split (found split by scored predicate): works at 4 and 8 leaves (exact on all 65,536 inputs); big sizes pending.
## Mistakes found and fixed
- A bug returned "stop" as "success" in the leaf lookup (blur failed at size 10); fixed. AVX stack misalignment crash (MinGW): fixed with -mstackrealign.

# Checkpoint 2 / final (10:05)
All experiments done (E1a, E1b, E2 + staged filter, E3 given/found/traces/fields, E4 case split + STOKE, E5 table, E6 project with 330 functions, 60 contract changes).
Result in one line: no exponential speed-up found. Backward don't-care blur is 8-200x faster than old enumeration at sizes 8-12 then hits a wall; linear scaling (up to 128 parts) only where the split is given or visible (traces, independent outputs, if-cases, interface dependency test, contract change). Forward abstraction with holes: sound, useless for speed. Chain split from end behaviour alone: not found.
The tool refused to write REPORT.md (harness rule for sub-agents); the full report is in the hand-back text. Logs: *.log, summaries: sum_e1b.py sum_logs.py sum_proj.py agg5.py.
Bug found by the all-input link check in my own project test: recheck rule missed functions whose contract changed (12 wrong); fixed.
