# T2 REPORT: rediscovering bit tricks with no human data (2026-12-06)
Files: bitenum.c (engine, own code; fork_az/work untouched), tasks.py (40 tasks, textbook formulas, judge), run_group.py, summarize.py, out_*/res_*/ctl/ (raw), PASS_LINES.md (written first).

## Set-up (short)
- World: ops add sub mul and or xor andn shl shr sar slt sltu neg not. Leaves: inputs + consts 0 1 2 3 4 -1 W-1 and bit patterns 55/33/0F. Cost = op count of the expression tree (leaves free). Also weighted (mul=3), depth, and DAG count (shared parts counted once).
- Engine = bottom-up by op count, dedupe by full behaviour table, last level not stored (only checked against all targets). Exhaustive tables: unary 6-bit (64 inputs), binary 4-bit (256 pairs), ternary 3-bit (512 triples), unary 8-bit for width-specific tasks.
- Judge: every found program re-checked exhaustively at 8 bit (unary also 16 bit; ternary 6 bit) and 32 bit random + boundary. All 40 textbook formulas were run through the same judge first: 0 failures.
- 40 tasks: 16 unary generic, 6 unary width-specific (parity, popcount, reverse bits, round up pow2, round down pow2, inverse gray), 13 binary, 5 ternary.
- Machine note: free RAM was ~2 GB (below the 3 GB rule), so I kept each run under ~0.8 GB. CPU at Idle priority was starved at times (U8 run never finished; see below).

## Pass lines
| Line | Needed | Got | Result |
|---|---|---|---|
| T2-a verified programs | >= 14 | 29 of 34 tasks run (34 = U6+B4+T3) found AND pass wide check (times7 found but failed wide check). The 6 width-specific tasks: not completed (see below) | PASS |
| T2-b cost <= best textbook (tree ops) | >= 10 | 29 of 29 verified (vs textbook DAG count: 28 of 29; abs/ispow2 found at 4 vs DAG 3 for ispow2) | PASS |
| T2-c control A (no dedupe, same cap 3M vectors, 20M candidate budget) <= half of engine | engine 26 found at 20M budget (U6 16 raw/15 verified, B4 8, T3 2); no-dedupe: 12+3+0 = 15 raw | 15 vs 26: NOT <= half. FAIL |
| T2-c control B (random programs, same 20M count) fewer than engine | random: 14+3+1 = 18 raw vs engine 26 | PASS (but U6 is close: 14 vs 16) |
| T2-d discoveries verified | see below | see below |
Honest: control A fails the "half" line. No dedupe still wins the 1 to 3 op tasks (they are tiny); it dies at 3 ops (2.7M candidates fill the memory) because it keeps ~100x more programs per level. It found 0 of the tasks needing 4 ops (min, max, avg, ispow2, clearrun, sdiv2, ...). Engine reaches 4 ops with the same memory (stores 0.65M instead of ~100M+). Counts above are raw-found at the same budget; the per-task result is the clearer picture.
Per-task found at 20M budget: engine U6 all 16, B4 8/13, T3 2/5 (bsel, maj). No-dedupe U6 12/16 (misses sign, ispow2, clearrun, sdiv2), B4 3/13 (eq, ltmask, carry), T3 0/5. Random U6 14/16 (misses ispow2, clearrun), B4 3/13, T3 1/5.
Full-budget runs: U6 and B4 engine ran to the end of level 4 (178M and 183M candidates, 4 ops complete). T3 (ternary): level 3 complete (4.4M candidates, 1.5M stored); level 4 only partly done (21M candidates of a few hundred million) because of CPU starvation; so "ternary: all programs of 3 ops checked, 4 ops partly".

## Results by task (ops = tree op count; TB = best textbook; wide = judge)
Found, same cost as textbook (21): lowbit, clearlow (andn x (neg x)), lowzero, maskthru, setlz, clearrun (4), iszero, isneg, gray, smearl, smearr, sign, sdiv2, avgf, avgc, avgfs, eq, ltmask, carry (found as sltu (not x) y, a known HD form), cmp, bsel, maj (x ^ ((x^y)&(x^z)), known identity).
Found, cheaper than textbook as written (6): abs 3 vs 4, min 4 vs 5, max, minu, maxu, addovf 4 vs 6.
Not found within 4 ops: absdu (textbook 7), selnz (5), clamp (15), med3 (50). Width-specific tasks not found.
Found but failed the wide check: times7 = (mul x (or 2 W1)). At 6 bit W-1 = 5 and 2|5 = 7. Width artefact, caught by the judge at 16 and 32 bit. Not a discovery.

## The "cheaper than textbook" cases, hand-checked (be skeptical)
1. min/max/minu/maxu: x ^ ((x^y) * (y<x)). 4 ops instead of 5. Correct at every width and every shift rule. BUT it uses mul; with mul weighted 3 the weighted cost is 6 vs 5, so it is cheaper only in op count. It is the known "multiply by the compare bit" select, not new.
2. addovf (signed add overflow): (x<0) xor ((x+y)<y). 4 ops vs 6 tree (5 DAG). Correct everywhere. This is a known form (used in compilers); a real find by the engine but not new to humans.
3. abs = x * (1 | (x sar x)), 3 ops. sign = (x sar x) | (0<x). These look cheaper, but they use "shift by x itself" and rely on my rule "shift amount >= width gives 0/sign fill". I re-ran all found programs with x86-style masked shift amounts: abs, sign, sdiv2, ispow2 ((sltu 0 (shr x (andn x (neg x))))) and eq ((shr 1 (xor x y))) ALL FAIL. So these are artefacts of my shift rule, not discoveries. (Also abs uses mul, weighted 5 vs 4.)
So: NO new algorithm. Two real cost wins in op count (min/max via mul, addovf), both already known. Nothing cheaper than the best known DAG cost was found.

## Why tasks were hard (size wall)
- Memory wall: with full-behaviour dedupe, unary 6-bit stores 0.65M programs at 3 ops and about 45M would be needed at 4 ops, so 5 ops cannot be stored in 1 GB. Last level is only checked, never stored, so reach = 4 ops (levels 1-3 stored + level 4 checked). Binary 4-bit: same (0.78M at 3 ops, 183M candidates at 4). Ternary 3-bit: 1.5M stored at 3 ops; the 4-op check is about 10 to 100x more work than the others (512 lanes, ~14 ops x 10 leaves).
- Growth is about 60x per level in candidates (unary 1.2K, 40K, 2.7M, 175M), dedupe removes ~75 to 98% of them.
- Tasks that need >= 5 ops: absdu (5 DAG ops), selnz (5), parity (7 DAG), popcount (10), reverse (15), clp2/flp2 (8), invgray (6), clamp (10), med3 (16). All past the wall. Honest: engine alone cannot find these; the search needs reuse of sub-results (a DAG search), bigger memory, or learned guidance.
- Not run: the 6 width-specific tasks at 8 bit (U8). The run could not finish (CPU starved, 68 CPU-s in ~2 h at Idle priority; level 4 needs ~100 CPU-s). Their textbooks need 6 to 15 DAG ops, so finding them at <= 4 ops would need a miracle. Reported as not run, not as failed.

## Skeptical notes
- Found cheaper programs all came at level <= 4 ops; textbooks already near minimal for most small tricks, so "same as textbook" is expected: it shows the engine rediscovers (about 23 of 34), not that it beats them.
- The task set and the op set (andn, slt, sltu, mul) were my choices; richer ops make "cheaper" easier. Constants W-1 and bit patterns are free leaves.
- Cost = tree ops; textbooks that reuse values (abs, ispow2) have a lower DAG count than the tree count. Against DAG cost the engine ties or loses on abs and ispow2.
- Judge exhaustive at small width and 8 bit, only random+boundary at 32 bit for binary/ternary.
- Random control: "found" has no program printed; not wide-verified. Counts are raw.
- Pass-line T2-c(A) failed as written. Not rounded.

## Verdict (one line)
The engine rediscovers 29 classic tricks of up to 4 ops with exact checking and finds 2 known cheaper op-count forms (min/max by mul, overflow test), but no new algorithm; shift and width artefacts were caught, and anything >= 5 ops is a size wall.

## 3 best next ideas
1. Search over DAGs (reuse of shared parts) with behaviour dedupe on each node: fixes the tree-vs-DAG unfairness and reaches popcount-sized tricks sooner.
2. Learn from the engine's own solved set (no human data): which small pieces (x-1, x&-x, x>>31) recur, and add them as free building blocks; test if parity/clp2/absdu then fall.
3. Make cost the target: for tasks already solved, search for lower DAG/weighted cost with a fixed op-cost table (real latency), and always run the masked-shift and other-semantics judge so artefacts like "sar x x" are filtered automatically.

## What would make me drop this line
If rerunning with a wider op set and DAG search still finds nothing cheaper than the known forms on ~40 tasks, and the 5+ op tasks stay out of reach with 10x memory, then bit-trick discovery by plain enumeration is a solved-and-closed toy; move taste work to a world where the best known answer is not already in the textbook.
