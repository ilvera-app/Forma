# speed1: faster shared builder, same decisions (2026-11-23 evening)
(Written by a helper agent; saved by the main session. Main session re-ran cmpres.cjs on both comparisons: 0 of 20 programs differ; b3 1.74x, b1 1.49x checks/s.)

## Summary
1. Profile: network forward pass 54% of time.
2. Fix: a ROW cache (the first 2 network layers depend on one example row; rows repeat a lot) + a wish cache that lives across rounds. Same float order: bit-for-bit the same numbers.
3. IDENTICAL results on 20 programs at a fixed check budget: 0 differ (built, program text, checks, rounds, WRONG).
4. Speed: big programs 1.70x CPU (1.74x checks/s); small 1.33x CPU (1.49x checks/s).
5. Not the 3-10x hoped: no single big cost left. Real batching / WebAssembly could give ~2x more but changes float rounding (needs a new check).
6. New: parallel runner (par.ts) and QUICK-SIGNAL mode (quick.sh: 10 fixed programs per size bucket, one line per config, a few minutes).
7. Compare configs with the SAME number of shards (one random generator per process).

## How to use (toyworld/speed1/)
`sh quick.sh cfg1,cfg2 [procs] [tag]`; `node par.ts cfgs b1,b2,b3,b4 <procs>`; fixed-budget compare: `MS=100000000 BUDGET=1500 node run.ts base b3 0 1 10 _tag`; `node cmpres.cjs A.jsonl B.jsonl`. This folder is now THE shared bench.
