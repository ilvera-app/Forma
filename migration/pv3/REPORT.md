# PV3: formal verification on the real functions (2026-11-27)
(Written by a helper agent; saved by the main session; main session recounted pv3/data/pv3_table.json.)
## Summary
1. All 70 typed Rust functions: 56 PROVEN, 2 BOUNDED, 0 REFUTED, 12 UNKNOWN (PV2: 28 of 61 proven).
2. Public API functions: 5 of 11 PROVEN (validateStrict, isTokenValid, getPosition, getMoonPosition, getMoonIllumination), 2 BOUNDED, 4 UNKNOWN.
3. Timeouts were an encoding problem: 3 index lemmas proven in float/bit-vector form (~1 s each).
4. Now supported: Date, records, Vec returns, Vec params (bounded <= 3), new Date, closures, reduce, destructuring, constant-size table loops.
5. Unbounded loop proofs: trimEnd, isTokenValid, unescapeQuotedPairs.
6. Every PROVEN re-tested vs node: 0 differences; planted bugs 22 refuted, 5 unknown, 1 equivalent mutant: 0 false proofs (16 of 28 newly proven functions planted).
7. Found and fixed a spec bug (str[x] for |x| >= 2^53).
8. Assumptions remain (pv3/PASS_LINES.md): trig/pow/number<->string/split/join/regex treated as equal on both sides; Math.round floating form tested (2,000,024 inputs) not proven.
Files: pv3/ (data/pv3_table.md, rust_p2.py, rust3.py, inv.py, lemmas3.py, big.py).
