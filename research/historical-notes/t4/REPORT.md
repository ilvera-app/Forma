# T4: enums, try/catch, tuples, null in typed Rust (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. Typed Rust 70 -> 82 of 181 (81 clippy + rustfmt clean); solid 42 -> 47; CP1 gate 58 -> 69.
2. Built: null as its own value, try/catch -> Result, narrowing, switch, replace-with-callback, read-only dict lookups with exact prototype-key behaviour, `in` on records, tuples, number|text|bool unions as Rust enums.
3. The gate caught 2 of its own false passes in a first run; fixed and fully re-run.
4. Not built: for-in, try/finally, new of classes/Array/Error, recursive types, typeof-narrowed unions, bn.js (leb128).
Files: t4/ (ty1/, gate/, table.md, run_final.sh).
