# R7: the real runtime's primitives as verified building blocks (2026-11-24 evening)
(Written by a helper agent; saved by the main session. Main session REPRODUCED the wrong tail/1: on a 10-item list the built version returns 5 items, JS returns 9.)

## Summary
1. 46 runtime primitives (String/Array/Math/Number/Object) READ as black boxes into concepts and added as decoder tokens; evaluator = the runtime itself (no re-implementation by hand).
2. Python mapping check: 45 SAFE with 0 differences over >= 2,400 aimed + 4,500 random inputs each; pow UNSAFE (V8 vs libm last bit). The harness is not blind (naive Python versions show 33-4,306 differences).
3. Decoder fine-tuned with the tokens: toy primitive items 67% solved.
4. REAL migration, same 64 functions: 18 built vs 6 in R6 (3x); 1 rejected by the aimed check (unescape); 17 claimed, all tested-only (no proof step).
5. BUT 1 claimed is WRONG: tail(arr) built as slice(arr, 1, 6): every test list had <= 5 items. Found by hand, not by the checker. So WRONG = 1 (pass line FAIL).
6. Many builds are near-identity or padded (trim(trim(x))); real work: clamp, round, sum, initial, intersection, take, trimStart/End.
7. Still open (46): case conversions, escape/unescape, mean/median, lerp, set operations, optional-arg variants.
8. Bigger search does not help: the limit is the decoder and its training data.

## Lesson (general rule, not per case)
Checks must include list/string SIZES beyond every literal and every probed constant (as edge1 did for string lengths), and a size-scaling probe (lengths 10, 50, 200). Proof would also have refused it (slice(a,1) vs slice(a,1,6) is not provable).

## Files (model/r7/)
PASS_LINES.md, PRIMITIVES.md, prims.mjs, jsrt7.py, check7.py, ts/, py/, out/ (concepts/, net_r7.npz, real_run.jsonl, py/*.py).
