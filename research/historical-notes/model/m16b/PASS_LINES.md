# M16b PASS_LINES. Written BEFORE the final runs. Never changed after.

## What is tested
Part 1-2 (leak test + bigger evaluation). Same concepts, same size buckets, same checker loop as M16 (96 samples x 4 rounds, counterexample rows, "correct" = fits all table rows AND equal to the true program on 150 fresh inputs).
Spec versions (the network is RETRAINED for each, same 90k train items, same visible-row seeds, same schedule, stopped after epoch 3 of a 6-epoch schedule like M16):
- SPEC-OLD (M16 net, all statements) = the leaky reference.
- A = LEAK-FREE: every statement "result = <formula>" is removed (these name an operation or restate the program). Kept: signature, shape/relation statements (type, length relations, bounds, value sets, monotone/odd/even, prefix/subsequence/sorted, threshold facts) + table rows.
- B = TABLE ONLY: no statements at all, signature + table rows.
- A-infer (extra): the OLD net with A statements at test time (no retraining), reported only.
Eval items: the first N >= 600 of the fixed shuffled order of the 1,400 eval items (same order as M16, so the first items overlap M16). Enumerator = size<=7 bottom-up in the same counterexample loop, 100 candidates per round (equal checks); also reported with 600 and 150k per round.
Wrong-spec control: outputs rotated by 7 rows, spec A.

## Pass lines, part 1-2
L1  Spec A, size 8-12: correct share >= 2x enumerator (equal checks) AND >= 5% absolute.
L2  Spec A, loop concepts (map/filter/fold), all sizes: correct share >= 2x enumerator (equal checks) AND >= 5% absolute.
L3  Spec B (tables only), size 8-12: correct share >= 2x enumerator (equal checks) AND >= 5% absolute.
L4  NO LEAK: spec A correct share at size 8-12 >= 75% of SPEC-OLD correct share on the SAME items (so the statements that restate the program were not what made it work).
L5  Size 13-20 with spec A: correct share >= 2%.
L6  Overfit share (fits rows but wrong on fresh) <= 10%, spec A.
L7  Wrong-spec control (spec A, rotated outputs): fits <= 2% of concepts (as in M16; it failed there at 11%).
L8  Sample size: >= 600 items finished for spec A and for spec B.

## Part 3: decoder inside the whole-project loop
Copy of M14 loop with the M14b checker (aimed edge questions in the loop's own check; M14b files copied, not changed), plus the decoder as a LEAF realiser. Order: the exact table lookup (old enumerator) first; if it finds nothing the decoder tries (same table, 96 samples x 4 rounds, counterexamples from the 80 rows; the result must match ALL 80 rows and then pass the loop's own check and the judge). Decoder = spec B net (tables only; no statements needed in the loop).
Sets: layer (57 graphs, same as M14), long30 (14), long100 (7). Root functions counted as in M14. The judge is the same final judge (2000 fresh + judge edge sets), plus re-judge with another seed.
Q1  WRONG = 0 over all roots of layer + long30 + long100 (decoder loop).
Q2  long100 built-and-right share >= 55.6% (M14: 50.6% + 5 points).
Q3  layer >= 64.7% and long30 >= 57.6% (M14 numbers; no loss).
Q4  Decoder-ON loop vs decoder-OFF loop (same M14b checker, same graphs): ON is higher on long100, and WRONG(ON) <= WRONG(OFF).
Q5  Wrong-behaviour control (outputs rotated, 5 layer graphs): decoder keeps <= 5% of attempted leaves.
Reported only: how many leaves the decoder closed, how many of those binder (map/filter/fold/let) concepts, time cost.
Words: PASS only if met as written; otherwise FAIL. No "partly".
