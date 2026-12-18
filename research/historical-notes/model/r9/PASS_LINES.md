# R9 PASS LINES (written BEFORE the final runs on the fresh sequences; never changed)

Written 2026-11-24 after the DEV learning run (seed 1001, 200 runs of 2-10 calls per class) had been started and partly seen (about 12 classes learned at that time), and BEFORE the fresh sets
(seed 7001: 60 runs x 50 calls per class; seed 7002: 20 runs x 200 calls per class) were looked at or used for anything.
Fresh sets are recorded from the real JS classes with new seeds; nothing was tuned on them.

Definitions
- Real class = one of the 124 real2 state concepts (42 classes, 74 object factories, 8 stateful closures).
- REBUILT EXACTLY = learned from the DEV runs only AND 0 mismatching steps on ALL fresh runs (len 50 and len 200): after every call the answer AND every observer equal the real JS (numbers by Object.is, failure = failure).
- RUST-EXACT = the printed Rust struct + impl, run on the same fresh sequences, gives the same answer and observers after every call as the recorded real JS.
- A class whose constructor failed in a run is skipped for that run (constructor failures are not modelled; counted and reported).

Lines
- L1 (the brief): >= 25 real classes rebuilt exactly.
- L1b (floor, declared now): >= 12 real classes rebuilt exactly.
- L2: every printed class: Rust compiles with `-D warnings`, and 0 mismatching steps on the fresh sets (RUST-EXACT for all printed classes).
- L3 (must-fail control): replace the answer of the most-called method of each rebuilt class by a wrong constant; on the fresh sets >= 90% of these wrong models must show mismatches (python replay), and the Rust version of the wrong model must show mismatches for every class tested.
- L4 (state is real): >= 4 rebuilt classes whose observers change during a sequence (not constant), counted from the fresh data.
- L5: report = number rebuilt by class size (methods: 1 / 2-3 / 4-8 / 9+) and the list of not rebuilt classes with the first reason.

How the verdict is written: each line PASS or FAIL separately. A FAIL is reported as FAIL. No rounding.
