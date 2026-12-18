# PV2: more proofs (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. Prover on ALL 61 typed Rust functions: 28 PROVEN (was 15 of 38), 0 refuted, 33 UNKNOWN (16 solver timeouts, 17 unsupported: Date/struct/Vec returns, new Date).
2. All 28 re-tested vs node (300 inputs each): 0 differences; planted bugs: 25 refuted, 12 unknown, 4 "proven" = equivalent mutants checked by hand: 0 false proofs.
3. New: lookup tables as finite maps, module constants, abrupt exits, regex shapes, Option returns; small lemmas proven (js_min, js_max, js_sign, to_int_or_inf).
4. Unbounded loops: an invariant engine (Houdini) works on a hand-made pair but proves NONE of the 61 yet (z3 cannot mix int and float index facts).
5. Remaining ASSUMPTIONS: trig/pow/number<->string/case/trim/regex equal on both sides; js_round, slice/substring/charCodeAt helpers not proven.
Files: pv2/ (api.py, rust_p2.py, rust3.py, inv.py, lemmas.py, data/).
