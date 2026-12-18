# PE PASS LINES (written BEFORE any result, 2026-12-06)
Unreachable set (10 tasks, not solved by t2 at <=4 ops): U8 width 8: parity popc rev clp2 flp2 invgray; B4 (2 inputs, 4 bit): absdu; T3 (3 inputs, 3 bit): selnz clamp med3.
Arms (same engine, same caps, same candidate budget, same levels):
 N = no blocks. L = blocks learned from the engine's own solved set (rounds 1,2,3). R = random blocks, same count/arity/size as L (3 seeds, mean and sd). H = blocks extracted from the human textbook formulas (oracle upper bound, NOT counted as a result).
Block = small pattern with a repeated hole (so it shares one sub-result = DAG sharing), cost = its inner op count. Cost table "ops" (all 1) and "lat" (mul 3, slt/sltu 2, rest 1).
Judge: every claimed program re-run at width 8 (unary all 256, binary all 65536, ternary 6 bit all + 8 bit 300k random), plus 16/32 bit random+boundary; under BOTH shift rules (saturating and x86 masked). Fails either -> artefact, not counted. Width-specific tasks: a program is "solved" at 8 bit; whether it also holds at 16/32 is reported separately.
- PE-a: L solves N_L of 10 unreachable tasks. PASS if N_L >= 2 AND N_L > N_none AND N_L > mean(R)+2 sd (R solves counted by same judge). State N_L, N_none, R mean +- sd, N_H.
- PE-b (early kill): if after round 2 L has no solved task that R (any of 3 seeds) and N lacks -> stop and report as KILLED.
- PE-c: learned blocks are real: >= 3 learned blocks are things a human would name (x-1, x&-x, x>>(W-1), x^(x>>1), t|(t>>k)...). Hand-checked list.
- PE-d (better than textbook): claim counts ONLY if program cost (DAG ops, or lat cost) < best textbook cost AND exhaustive at 8 and 16 bit (unary; for binary/ternary exhaustive at 16 bit is not feasible -> then NOT claim-eligible unless exhaustive 16 done), boundary+random at 32 and 64 bit, both shift rules agree. Otherwise reported as "not a claim".
- PE-e: cost target with lat table: report tasks where lat-optimal program differs from textbook lat cost; same eligibility as PE-d.
No result is rounded up. Anything that fails is written as FAIL.
