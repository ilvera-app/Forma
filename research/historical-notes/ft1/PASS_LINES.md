# FT1 PASS_LINES (written BEFORE the runs, 2026-11-25). Never changed after.

Libraries (chosen before any result, all held out: 0 items of them in data_night/out/train.jsonl):
string-similarity (3 fns), fill-range (core 8 helpers + fill fns), dequal (dequal + find + lite/alts variants).

Pass lines (all must hold; a miss is FAIL, never rounded):
P1. Every function claimed "rebuilt" has 0 mismatches vs the REAL JS function on fresh inputs (Rust vs node), at least 1000 cases per function, inputs not used for building.
P2. Every function NOT rebuilt appears in the per-library list with a plain reason (can't) and a label. No function silently missing: functions total = rebuilt + can't.
P3. The Rust crate (one per library, from the printer, names from READ, shipped tests) compiles with RUSTFLAGS=-D warnings and `cargo clippy -- -D warnings` clean. (Clippy allows only if the printer already adds them for degenerate programs; each allow is listed.)
P4. No hand-written library code: every rebuilt function body comes from net + realiser output (the program tree), printed by the existing printer. Hand-written = only drivers/scripts.
P5. Proof label: "proven" only if a K2/Lean trail exists for that function; otherwise "tested" (exact-checked vs the real function on aimed + literal + mutation inputs). No proof claimed without a trail.

NOT a pass line: the share rebuilt/proven. It is the RESULT.
