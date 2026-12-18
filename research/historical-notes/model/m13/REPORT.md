# M13: proven moves inside the loop (2026-11-24 day)
(Written by a helper agent; saved by the main session. Main session read out/summary.md (matches) and re-ran the move self-test: SELFTEST PASS (0 bad).)

## Summary
1. The 84 proven moves (+ add/mul swap, map fusion) are inside both loops; every step carries its Lean theorem name.
2. Uses: rewrite every final program to a smaller normal form; CERTIFY a finished program equal to the spec program by proven steps (certified programs skip the test rounds); map fusion splits hard list concepts.
3. Built the same with and without moves everywhere (combined big40 22 vs 22; learned-only 9 vs 8 = noise); WRONG 0 in all 16 runs; time same or lower (0.99x / 0.91x).
4. FULL PROOF TRAIL: 62.7% of built programs (combined), 75.6% (learned-only): proven equal to the spec by theorem steps, not just tested. Without "identical text" cases: ~52-54%.
5. 0 certified programs judged WRONG; self-test 0 bad of 1,974 + 60 + 653 instances.
6. Moves do NOT raise built (an equal program has an equal table): they help the PROOF and the FORM, not the search. Fusion won 0 times on the real sets.
7. Limit: a proof needs the spec as a program (translation/migration case), not only input/output pairs. The TS matcher is tested, not proven.

## Files (model/m13/)
PASS_LINES.md, run_final.sh, summ13.js, lib/ (moves.ts, cert.ts, prover.ts, fuse.ts, test_moves.ts), comb/, lrn/, srv/, out/ (summary.md, examples_*.json).
