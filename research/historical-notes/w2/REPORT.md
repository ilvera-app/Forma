# W1: widen the learned model's language for real code (2026-11-25 morning)
(Written by a helper agent; saved by the main session. Main session counted out/final_held_*.jsonl: 347 open, 72 exact-checked (incl. 42 constant-output, not counted), 55 lost after counterexamples, 29 no job, 14 refuted.)

## Summary
1. COVERAGE x4-x7: real concepts the language can express: train 10.1% -> 44.8%, held 8.8% -> 58.2%.
2. Added: ANY/union sort (13 shapes), list-of-any, 52 runtime primitives as tokens (trim, toUpperCase, split, indexOf, Math.*), real literals, records of any size. Vocabulary 136 -> 492 tokens.
3. Not added yet: maps/objects with string keys (1,146 concepts), functions as arguments, failure as an output.
4. Stronger aimed inputs refuted 55% of T1's "exact-checked" programs.
5. SOLVED on held-out repos (exact vs the real function, non-constant): 30 of 517 (line 33: FAIL); hand check 23 of 30 truly right (line 25: FAIL); 7 wrong are identity fits of string functions that only change special inputs.
6. Re-check with new seeds: 0 of 30 differ.
7. REGRESSION: the widened net does worse in the old loop: 148 vs 166, WRONG 0 (it forgot some toy skill).
8. Verdict: the language widening is real; the net is still too weak on real code (mostly small type tests and one-call primitives).
Next: objects/maps + failure as output, a regression guard (more old-data replay), a mutation-based input generator that drives inputs into the output-changing branch.
Files: w1/ (PASS_LINES.md, lib/, ts/, loop/, runs/, out/).
