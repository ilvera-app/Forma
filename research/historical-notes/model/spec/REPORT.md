# M1+M2: the spec logic and concept graphs (THE MODEL, part 1) (2026-11-23 night)
(Written by a helper agent; saved by the main session. Main session read pin_result.json, controls_result.json, lean/summary.json: all match.)

## Summary
1. SPEC LOGIC built, language independent: value sorts, statements as JSON (for-all relations, fails-when, effects with count/order, case tables, compose), an evaluator, a Lean translation for the numbers+booleans part.
2. Safety: planted false statements 1517/1517 rejected; false table cases 900/900; false effect statements 1018/1018; 887 mined statements re-checked, 0 refuted.
3. Lean: 3,091 theorems made, 3,085 accepted; 2,904 planted false variants: 0 accepted. Standard axioms, no sorry.
4. PIN: statements + aimed table pin behaviour for 178 of 180 real functions (98.9%). STATEMENTS ALONE pin 173 of 180 (96%). (Pin = no tried wrong version of 1,159 survives.)
5. CONCEPT GRAPHS for: 180 real functions, 12 toy repos (long30/long100), 335 toy programs (sizes 3-40), 60 effect programs; train + held-out split each.
6. Re-realise: 175/175 real, 640/640 repo functions, 335/335 toy, 60/60 effect programs give back the original behaviour (effects: result + call trace). 5,000+ cuts all pass.
7. 5 real functions stay OPEN (no cut) and are listed as open.
8. Tables are AIMED at branch edges (own constants, neighbours, NaN/Inf/-0, crossed).
9. LIMITS: toy/repo graph structure comes from the generator's tree (tests the pipeline, not discovery); only real uses black-box rebuild structure. Lean covers numbers/booleans only; "never fails" proofs are weak (Lean model is total). Real set = the easy 2.1%.
10. Format: model/spec/GRAPH_FORMAT.md (conceptgraph/1); data in out/*.json.

## Files (model/spec/)
spec.ts, mine.ts, graphs.ts, build_sets.ts, effects.ts, lean.ts, run_lean.ts, pin.ts, controls.ts, verify.ts, GRAPH_FORMAT.md, PASS_LINES.md, out/, lean/.
`node build_sets.ts real|long30|long100|toy`; `LEANCASES=16 node run_lean.ts`; `node controls.ts`; `node pin.ts`; `node verify.ts <set>`.
