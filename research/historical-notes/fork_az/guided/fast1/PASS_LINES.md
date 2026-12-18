# FAST1 pass lines (written BEFORE any result, 2026-12-10)

Goal: same exact answers as the plain engines, 30-300x more candidates per second, then show the reach this buys.
Old engines: loop2/eng.c run_loop (driver loop2/ints.py search), loop2/slp.c slp_search (driver slp.py).
"Candidate" = the same unit the old engine counts (loop: tree x header x premode x post; slp: DFS node).
Families (loop2 part 1): smear, invgray, parity, flp2, clp2, popc, rev; spec widths 2,4,8 together.

## Correctness (gate for every idea; a failing idea is reported as a failure, not used)
- C1 loop engine: for each of the 7 families, the set of spec-fitting (tree, header, premode, post) tuples of the new engine
  is IDENTICAL to the old engine's set, for every searched tree level (same tree list, same header list). Any difference = FAIL.
- C2 slp engine: absdu with sltu (5 ops), absdu without sltu (5 ops), absdu with msb (5 ops), absdu with umin/umax (4 ops):
  the set of solutions (normalised: dead code removed, independent steps put in canonical order) is IDENTICAL to the old
  engine's set (old engine run with a raised solution cap so it is not cut at 64).
- Pruning ideas (equivalence, symmetry) count only if they pass C1/C2.

## Speed (single thread first, then threads)
- S1 loop engine, single thread, engine time per family: >= 30x the old candidates/s on every family (PASS), >= 100x (strong).
- S2 loop engine with <= 10 threads: >= 100x old (PASS), >= 300x (strong). Note: other helpers run on this PC, so thread
  numbers are taken under load and are reported as measured.
- S3 slp engine: >= 10x old nodes-equivalent per second on absdu 5 ops (same answers).
- Ablation: each idea on its own (on/off) with its measured factor. Labels: "constant factor" (same growth) or "changes growth"
  (the factor grows with program size, measured at >= 2 sizes).
- GPU estimate: operations per candidate measured; GPU speed is an ESTIMATE only (no GPU here, none rented).

## Reach (old vs new, same machine, same answers)
- R1: largest loop-body size (tree level) fully searched within 1 s, 10 s, 100 s (per family and overall). PASS if new reaches
  at least one more level than old within 100 s.
- R2: slp: largest op count fully searched within 1 s / 10 s / 100 s for absdu without sltu.
- R3: does the speed-up grow with size? Reported with numbers (no line).

## Hardest open items (each reported found / not found, with the search size)
- H1 the 2 of 8 hard tricks LOOP1 could not do: rev and absdu (absdu WITHOUT sltu/umin/umax/compare). PASS for absdu only if a
  width-general program (exact widths 2..8 exhaustive, 16/32/64 sampled) is found with no order primitive.
- H2 binary search style program (integer log2 / isqrt by halving steps) found by the fast engine from small widths and exact at
  bigger widths. Reported; no hidden help.

Resources: <= 10 threads in ONE process, BelowNormal, <= 4 GB RAM, one waiter with timeout, disk C > 20 GB, no money.
