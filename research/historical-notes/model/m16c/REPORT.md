# M16c: the learned decoder inside the whole-project loop, FULL sets (2026-11-24 evening)
(Written by a helper agent; saved by the main session. Main session re-ran summ_c.py: matches.)

## Summary
1. FULL sets, same checker, decoder ON vs OFF, root functions built AND judged right:
   layer (58 graphs, 1,114 roots): 63.8% -> 74.7% (+10.9); long30 (14, 420): 53.6% -> 72.6% (+19.0); long100 (7, 700): 50.3% -> 73.6% (+23.3).
2. WRONG = 0 on every full set, ON and OFF.
3. Better on 39 of 58 layer graphs (worse on 2), 12 of 14 long30 (worse 0), 7 of 7 long100.
4. Training 6 epochs vs 3: no real difference in the loop (73.6 vs 73.4).
5. The gain GROWS with project size (+11 / +19 / +23 points).
6. Wrong-spec control fits 7% (line 2%: FAIL) but 13 of 14 fits are constant-output items where rotating changes nothing; 0.5% on the others.
7. Eye reading of 10 decoder pieces: 7 sensible, 3 bloated (dead parts, one 126-node constant).
8. Costs ~1.7-1.9x time per graph. union sets not finished (load cut on owner's request).

## Files (model/m16c/)
PASS_LINES.md, summ_c.py, train.py, out/net_B.npz (6-epoch), out/net_B_ep3.npz, out/final/ (off_*, on6_*, dec_exprs.log), out/gcB_0.jsonl.
