time: 2026-12-06T21:44:14.065Z
source: agent-addbd26d203189677.jsonl
(helper output, saved verbatim; not owner text)

T2 done. Full report: C:\Users\ilver\Desktop\AI\fork_az\taste\t2\REPORT.md.

Verdict: the engine rediscovers 29 classic bit tricks (up to 4 ops) with exact checking and finds two known op-count wins (min/max via mul, signed add overflow test), but no new algorithm; 5+ op tasks are a size wall.

Pass lines: T2-a PASS (29 of 34 run tasks verified at wider width). T2-b PASS (29/29 on tree ops, 28/29 on DAG). T2-c control A (no dedupe) FAIL: 15 vs engine 26, not <= half. Control B (random) PASS: 18 vs 26. Artefacts caught: times7 (width), abs/sign/sdiv2/ispow2/eq (only work with saturating shifts; fail under masked shifts). Not found (>=5 ops): absdu, selnz, clamp, med3, parity, popcount, reverse, clp2/flp2, invgray. The 6 width-specific 8-bit tasks were not run to completion (CPU starved); the ternary 4-op level was only partly searched.

Next ideas: DAG search; learn recurring building blocks from the engine's own solved set; fixed latency cost plus an automatic masked-shift judge. Drop this line if a wider op set plus DAG search still finds nothing beyond known forms.
