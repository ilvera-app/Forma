# P2: proofs at scale (2026-11-27)
(Written by a helper agent; saved by the main session; main session ran the API on isWildcard.)
## Summary
1. One-call API p2/api.py verify(lib, name, rust_file) -> PROVEN / BOUNDED / REFUTED(counterexample) / UNKNOWN(why).
2. Printed typed Rust vs lifted original: 15 of 38 PROVEN (unbounded, for the printed types), 23 UNKNOWN, 0 refuted.
3. Old sx1 "proofs" that only held for primitive inputs are no longer counted (object witnesses built and re-run in node).
4. Planted bugs: JS 93 of 93 refuted, 0 false proofs; Rust 13 of 20 refuted, 7 only UNKNOWN (no false proof).
5. JS-side support unchanged (61 of 181); restructured vs original 4 proven.
6. Holes: float rounding lemma (Math.round), typed arrays, loops beyond 4 unrolls, string split/destructuring/closures.
7. Assumption: hard primitives (number->string, trig, regex) are treated as equal on both sides.
