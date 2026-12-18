# DX1: why the gains were small, and what the core must change (2026-11-25)
(Written by a helper agent; saved by the main session. Main session recounted out/sk1000_h6.jsonl: 766 of 1000 solved, 30 wrong-accepted.)

## Summary
1. BOTTLENECK = the one-shot decoder writing a whole program: per node right ~55%; errors pile up down the tree; in 148 of 153 failures NO sample fits the table.
2. More rows change nothing (all rows 61.8 = 6 rows 61.8); perfect top 2 levels give 84.5%; ceiling is high (every program in the vocabulary; >= 8% of tables ambiguous).
3. A plain no-AI bottom-up enumerator matches the net per unit of time and stalls near 62-63%.
4. HYBRID WORKS: net proposes whole programs, exact bottom-up search REPAIRS one subtree of each (sketch-and-fill): 77.2% vs 61.8% at the same time (400 items); 76.6% vs 51.2% on 1000 items; on loop items 67% vs 51%.
5. Cost: wrong-accepted fits rise to 3.0% (table fits that differ on fresh inputs): the loop's own check + counterexample round must keep WRONG 0.
6. First execution-guided value scorer: no gain (crude).
7. Open concepts of the 12-layer loop: one-shot 0 of 22; search + hybrid found exact table fits for 16 of 22.
8. CORE CHANGE: the net proposes STRUCTURE (skeleton); exact execution builds and repairs the pieces. Next: repair inside loop bodies, two holes, train the net on partly-right skeletons.
Files: dx1/ (enum.ts, genum.ts, oracle.py, sketch_gen.py, out/, tables.md).
