time: 2026-12-06T21:34:51.030Z
source: agent-addbd26d203189677.jsonl
(helper output, saved verbatim; not owner text)

T2 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\taste\t2\REPORT.md (code: bitenum.c, tasks.py, run_group.py in same folder; PASS_LINES.md written first).

Set-up: 40 classic bit-trick tasks with textbook formulas (all textbooks pass the judge). Engine = bottom-up by op count with behaviour dedupe; exhaustive tables at small width (unary 6-bit, binary 4-bit, ternary 3-bit), wide check exhaustive at 8 bit (16 for unary) + random/boundary 32 bit. Unary and binary searched completely through 4 ops; ternary complete through 3 ops only.

Pass lines:
- T2-a (>=14 verified): PASS, 29 of 34 run tasks.
- T2-b (cost <= textbook for >=10): PASS, 29/29 on tree ops, 28/29 on DAG count.
- T2-c control A (no dedupe, same cap, 20M candidates; needed <= half of engine): FAIL. 15 raw vs engine 26; it wins 1-3 op tasks but finds none needing 4 ops.
- T2-c control B (random, same budget; needed fewer): PASS, 18 vs 26 (unary close, 14 vs 16).
- T2-d: discovery claims checked below.

Discoveries: no new algorithm. Two real op-count wins, both already known: min/max (signed+unsigned) as x ^ ((x^y)*(y<x)) = 4 ops vs 5 (not cheaper if mul weighted 3); signed add overflow as (x<0) xor ((x+y)<y) = 4 vs 6 (5 DAG). Artefacts caught: times7 = mul x (or 2 W1) works only at 6/8 bit (fails 16/32); abs = x*(1|(x sar x)), sign, sdiv2, ispow2 via shr, eq = (shr 1 (xor x y)) only work if shift amount >= width saturates; all fail under x86-style masked shifts.

Hard tasks / size wall: candidates grow ~60x per level (unary 1.2K, 40K, 2.7M, 175M); level 5 would need ~45M stored programs, over 1 GB. Not found (need >=5 ops): absdu, selnz, clamp, med3, parity, popcount, reverse, clp2/flp2, invgray. The 6 width-specific 8-bit tasks were NOT run to completion (CPU starved at Idle priority, ~68 CPU-s in ~2 h; killed); reported as not run, not failed. Ternary 4-op level only partly searched (~21M candidates).

Machine notes: free RAM was ~2 GB (under the 3 GB rule), runs kept under ~0.8 GB. I accidentally overlapped job chains, killed the extras, and stopped my own processes. Folder ~275 KB.

Verdict: the engine rediscovers 29 classic tricks of up to 4 ops with exact checking and finds two known op-count wins but no new algorithm; anything needing 5+ ops is a size wall.

3 best next ideas: (1) DAG search with shared sub-results and per-node behaviour dedupe; (2) learn recurring small building blocks (x-1, x&-x, x>>31) from the engine's own solved set, no human data, and test whether parity/absdu/clp2 then fall; (3) make cost the target with a fixed latency table and always run a masked-shift/other-semantics judge to filter artefacts like "sar x x".

Drop this line if: a wider op set plus DAG search still finds nothing cheaper than known forms on ~40 tasks and 5+ op tasks stay out of reach with 10x memory; then move taste work to a world where the best answer is not already in a textbook.
