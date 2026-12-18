# T3 PASS_LINES (written BEFORE the final runs; not changed after)
Same frozen list: the 181 functions of rb1 (20 libraries). No function added or dropped. A failure is never rounded into a pass.

## What "pass" means in T3 (stricter than T2)
SCORE 2 (typed Rust, no dynamic value type) counts a function only if ALL hold:
- P1  The printed file is SELF-CONTAINED (runtime inlined: t3/ty1/rt/rtlib.rs), and `rustfmt --check` is clean.
- P2  `rustc -D warnings` is clean AND `clippy-driver -D warnings` is clean on the whole file (printed code + driver + runtime).
       The runtime allows only these lints on purpose (bit-exact fdlibm port): dead_code, approx_constant, eq_op, if_same_then_else, needless_range_loop, explicit_counter_loop, suspicious_else_formatting. Printed code has NO `allow` of any lint (cargo clippy --fix + rustfmt are run on it).
- P3  0 mismatches vs node on >= 20 typed inputs (generated + aimed + the library's own recorded calls), with value, thrown class + message.
- P4  CP1 GATE (cp1/gate.py rules G1..G7 imported read-only) on the cp1 recordings (cp1/rec/*.cases.jsonl, hash-locked, read only), replayed with t3/gate/judge.mjs: 0 mismatches on >= 20 replayable cases, anti-cheat G3, no unwrap G4, size G5, error paths G6, build G7.
The headline T3 numbers are: (a) typed-pass by P1+P2+P3, (b) GATE-pass by P1..P4. Both are reported. Old T2 numbers (61 typed-pass, 38 solid, 30 clippy-clean) are the "before" column.

## Domain rules (decided before the runs)
- D1  JS null is NOT an Option. Option<T> = T or undefined. A recorded case with null for an Option slot is OUTSIDE the typed domain (counted as skipped, never as pass). Strict tests `=== null` / `!== null` are not printed (unprintable, reason given).
- D2  Strict equality / inequality between two known different primitive types (number vs string, value vs undefined for a non-optional value) is folded to a constant: the branch it guards is not printed. The inputs are then restricted to the types the library's own calls and the intent files (in1/intent) use (example: ngeohash encode(number, number, number)). Calls outside these types are skipped by the judge and make the function "not solid".
- D3  Prototype keys (constructor, __proto__): typed functions here never look up a text key on an object (that stays unprintable), so no inherited-key behaviour exists in printed code. Any function that does so is refused, not guessed.
- D4  Callbacks: map, filter, forEach, some, every, reduce (with start value), find, findIndex, sort(cmp) with an inline function or a named top-level function become Rust closures + loops. A callback that throws, or calls a throwing function, is refused.
- D5  "solid" = typed-pass AND every library call recorded for it fits the typed domain (as in T2).

## What is NOT claimed
Tests, not proofs (level TESTED). Unions as real Rust enums are NOT built (see report: only domain choice + constant folding). Speed: one compile per FUNCTION file (the gate needs one file per function); no one-crate-per-library batch.
