time: 2026-12-06T21:28:17.838Z
source: agent-addbd26d203189677.jsonl
(helper output, saved verbatim; not owner text)

T2 done. Final report is fork_az/taste/t2/REPORT.md. Code is bitenum.c, tasks.py and run_group.py in the same folder. PASS_LINES.md was written before any result.

**Set-up**
- 40 classic bit-trick tasks. Each has a textbook formula, and the judge confirmed all textbook formulas.
- Engine: bottom-up by op count with behaviour dedupe.
- Wide check: exhaustive at 8 bit (16 bit for unary), random plus boundary at 32 bit.
- Cost: tree op count, with weighted (mul = 3), depth and DAG count also reported.
- Reach: unary 6-bit and binary 4-bit were searched through 4 ops completely. Ternary 3-bit was complete only through 3 ops.

**Pass lines**
- T2-a (verified programs >= 14): PASS, 29 of 34 run tasks.
- T2-b (cost <= textbook for >= 10): PASS, 29 of 29 on tree ops, 28 of 29 on DAG count.
- T2-c control A (no dedupe, same memory cap, same 20M-candidate budget; needed <= half of the engine's count): FAIL. It found 15 raw against the engine's 26. It misses every task that needs 4 ops, but wins the 1 to 3 op ones. I did not round this up.
- T2-c control B (random programs, same 20M budget; needed fewer than the engine): PASS, 18 against 26. On the unary group it was close, 14 against 16.
- T2-d (discovery claims must survive checking): the one cheaper-than-textbook claim that is a real op-count win survived (see below).

**Discoveries, checked by hand**
- No new algorithm.
- Two real op-count wins, both already known:
  - min/max (signed and unsigned) as x ^ ((x^y) * (y<x)). That is 4 ops against 5. With mul weighted 3 it is no cheaper.
  - Signed add overflow as (x<0) xor ((x+y)<y). That is 4 ops against 6 (5 as a DAG).
- Artefacts caught:
  - times7 found as (mul x (or 2 W1)). It only works at 6 and 8 bit, because W-1 | 2 = 7 there. It failed the 16-bit and 32-bit check.
  - abs = x*(1|(x sar x)), sign, sdiv2, ispow2 via shr and eq = (shr 1 (xor x y)) are not discoveries. They only work if shifting by an amount >= the width gives 0 or the sign fill. When I re-ran them with x86-style masked shift amounts, all of them failed.

**Why tasks were hard (size wall)**
- Candidates grow about 60x per level. Unary 6-bit is about 1.2K, 40K, 2.7M, then 175M.
- Level 5 would need about 45M stored programs, which does not fit in 1 GB.
- These tasks need 5 or more ops (DAG count) and were not found: absdu, selnz, clamp, med3, parity, popcount, reverse, round up/down to a power of two, inverse gray.
- The 6 width-specific tasks (8 bit) were not run to completion. The machine was too busy, and my Idle-priority run got about 68 CPU-seconds in about 2 hours before I killed it. Their textbooks need 6 to 15 ops, so a result there was very unlikely. I report them as not run, not as failed.
- The ternary 4-op level was only partly searched, about 21M candidates.

**Machine notes**
- Free RAM was about 2 GB, under the 3 GB rule. I kept runs under about 0.8 GB.
- I accidentally started overlapping job chains. I killed the extras and stopped my own processes. Folder size is about 275 KB.

**Verdict:** The engine rediscovers 29 classic tricks of up to 4 ops, with exact checking, and finds two known op-count wins but no new algorithm. Anything needing 5 or more ops is a size wall.

**3 best next ideas**
1. Search over DAGs, so shared sub-results are reused and tree-versus-DAG cost stops being unfair. This should reach popcount-sized tricks sooner.
2. Learn which small building blocks recur in the engine's own solved set, such as x-1, x&-x and x>>31, with no human data. Add them as free pieces and test whether parity, absdu and round-up-to-power-of-two then fall.
3. Make cost the target with a fixed latency table, and always run a masked-shift and other-semantics judge so artefacts like "sar x x" are filtered out automatically.

**What would make me drop this line:** If a wider op set plus DAG search still finds nothing cheaper than the known forms on about 40 tasks, and the 5-plus-op tasks stay out of reach with 10x the memory, then plain enumeration for bit tricks is a closed toy. Taste work would then move to a world where the best answer is not already in a textbook.
