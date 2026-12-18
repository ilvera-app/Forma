# M16b: decoder leak test + the learned decoder INSIDE the whole-project loop (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/summ_loop.txt: per-graph OFF vs ON lines match; 7 of 7 long100 graphs in both runs.)

## Summary
1. LEAK TEST: decoder retrained without formula statements (A) and with tables only (B): sizes 8-12 46.4% / 45.3% vs enumerator 8.9% at equal checks (5x); loops 49.7% vs 6.7% (7x); 13-20 nodes 27.8%. No big leak (A is 88% of the old spec on the same items). Overfit 2.6%.
2. Wrong-spec control still fits 7% (line 2%: FAIL; mostly near-constant outputs).
3. THE LEARNED DECODER INSIDE THE WHOLE-PROJECT LOOP (real checker, callee literals + literal-pair sums in the loop's own check): long100: 73.4% of root functions built AND right vs 50.3% with the decoder off (same checker, same 7 graphs; better on all 7).
4. Subsets: long30 78.3% (M14 66.7% on the same graphs), layer 67.9% (M14 62.8%).
5. WRONG = 0 on all 976 roots run with the decoder (and 0 of 700 off). Not yet shown on the FULL layer/long30 sets.
6. Rotated-output control: 0 of 88 decoder tries kept.
7. Much of the gain is a chain effect: ~100 decoder-closed leaves unlock ~160 more roots that call them.
8. Cost +12% time. Some decoder programs are odd or bloated (dead parts).

## Files (model/m16b/)
PASS_LINES.md, prep2.py, train.py, out/net_A.npz, out/net_B.npz, gen.py, dec.py, diff14.py, run14.py, ts/srv.ts, ts/edgegen2.ts, summ3.py, summ_loop.py, out/summ3.txt, out/summ_loop.txt, out/final/.
