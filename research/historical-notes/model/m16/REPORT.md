# M16: a LEARNED tree decoder that generates whole pieces (up to ~20 nodes) (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/summary.txt: matches. PARTIAL run: 268 of 1,400 planned items; ablations tiny.)

## Summary
1. A learned typed tree decoder (numpy, 136 tokens incl. map/filter/fold with bound variables, records) GENERATES a whole realisation from the concept's spec; every sample checked; counterexample rows added; 4 rounds x 96 samples.
2. Trained on 90k true realisations (model/data train), stopped at 3 of 6 epochs.
3. AT EQUAL CHECKS it beats the size<=7 enumerator by far: sizes 8-12: 44.0% correct vs 6.6%; LOOP concepts 55.3% vs 7.9%; sizes 13-20: 37.3% vs 4.5%.
4. Even with ~70x more checks the enumerator stays behind (8-12: 20.9%, loops 22.4%).
5. Overfit only 2.5% (fits rows, wrong on fresh); twins are only 5% of the test.
6. FAILS: wrong-spec control fits 11.1% (line 2%; mostly near-constant outputs); no-spec ablation not much worse at 5-12 (the checker loop does a lot of the work); the spec matters most at 13-20 (41.7% vs 8.3%, n=12).
7. Many "big" successes are SHORTER equal programs (dead parts in the data): only 24 of 268 realised with >= 8 nodes.
8. Possible LEAK: spec statements like "result = add(input1, input2)" may restate the program; not yet tested without them.
9. Random-program data only; not yet run on real code or inside the loop.

## Files (model/m16/)
m16lib.py, net.py, train.py, gen.py, checker.ts, enumrun.ts, dump.ts, prep*.py, summ*.py, run_all.sh, PASS_LINES.md, out/ (net_final.npz, summary.txt, g_*.jsonl, enum_*.jsonl).
