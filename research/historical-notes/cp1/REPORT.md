# CP1: competitor-style record / replay / gate on top of our checker (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. 124,171 hash-locked recorded cases for the 181 frozen functions (aimed + trap corpus + derived strings + 390 harvested own-test/README calls + 3,475 the libraries' own calls); lossless codec; run twice with shifted clock/random.
2. Re-judge of 371 earlier passes: 323 clean, 10 CONFIRMED WRONG (src1 8, ty1 1, lw1 1; e.g. typed Option cannot tell null from undefined; prototype keys like "constructor"/"__proto__"), 37 unresolved (function/class inputs the codec cannot rebuild).
3. GATE passes 0 Rust functions: all fail G7 (not rustfmt-clean; src1 runtime fails clippy -D warnings). Without G7: 122 src1, 35 ty1, 20 lw1-Rust.
4. Levels: 12 PROVEN (lw1 printed Rust, via p2), 0 false proofs; anti-cheat found 0 cheaters; G4/G5/G6 caught a few.
5. Honest: typed score is not above the translator under the gate yet.
Files: cp1/ (record.mjs, rejudge.mjs, gate.py, API.md, rec/, out/GATE.json, out/refutations.md).
