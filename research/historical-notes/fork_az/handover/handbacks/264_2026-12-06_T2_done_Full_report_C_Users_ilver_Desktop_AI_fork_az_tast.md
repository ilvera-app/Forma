time: 2026-12-06T21:35:46.251Z
source: agent-addbd26d203189677.jsonl
(helper output, saved verbatim; not owner text)

T2 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\taste\t2\REPORT.md (code: bitenum.c, tasks.py, run_group.py there; PASS_LINES.md written first).

Verdict: the engine rediscovers 29 classic bit tricks (up to 4 ops) with exact checking and finds two known op-count wins, but no new algorithm; anything needing 5+ ops is a size wall.

Pass lines: T2-a PASS (29 of 34 run tasks found and wide-verified). T2-b PASS (29/29 cost <= textbook on tree ops, 28/29 on DAG count). T2-c control A (no dedupe, same cap and 20M budget) FAIL: it found 15 vs engine 26, not <= half; it wins 1-3 op tasks but finds none needing 4 ops. T2-c control B (random) PASS: 18 vs 26 (unary close, 14 vs 16). T2-d: see below.

Discoveries: none new. Real op-count wins, both already known: min/max via x ^ ((x^y)*(y<x)) = 4 ops vs 5 (not cheaper if mul weighted 3); signed add overflow (x<0) xor ((x+y)<y) = 4 vs 6. Artefacts caught: times7 = mul x (or 2 W1) only works at 6/8 bit; abs, sign, sdiv2, ispow2, eq built on "shift by x itself" only work if over-width shifts saturate and all fail under x86 masked shifts.

Size wall: ~60x candidates per level; level 5 would need ~45M stored programs (>1 GB). Not found (need >=5 ops): absdu, selnz, clamp, med3, parity, popcount, reverse, clp2/flp2, invgray. The 6 width-specific 8-bit tasks were not run to completion (CPU starved at Idle priority; killed) - reported as not run. Ternary 4-op level only partly searched.

Machine notes: free RAM ~2 GB (under the 3 GB rule), runs kept under ~0.8 GB; I accidentally overlapped job chains, killed the extras and my own processes. Folder ~275 KB.

3 best next ideas: (1) DAG search with shared sub-results; (2) learn recurring building blocks from the engine's own solved set (no human data) and test whether parity/absdu/clp2 fall; (3) fixed latency cost table plus an automatic masked-shift/other-semantics judge to filter artefacts.

Drop this line if a wider op set plus DAG search still finds nothing cheaper than known forms on ~40 tasks and 5+ op tasks stay out of reach with 10x memory.
