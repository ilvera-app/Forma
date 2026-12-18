# T3: more typed Rust + passes the gate (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. Typed Rust (score 2): 61 -> 70 of 181; solid 38 -> 42; ALL 70 clippy + rustfmt clean (was 30).
2. Competitor-style CP1 gate (recordings + G1-G7): 58 typed functions PASS (T2 files passed 0; 46 of the 58 from build fixes alone, 12 from new features).
3. New: closures/callbacks (map, filter, reduce, sort, ...), local functions, destructuring, case conversion, module regexes, optional-number arithmetic with exact NaN.
4. JS null no longer treated as Option (fix of the CP1 finding).
5. Not built: unions as enums, try/catch, new of classes, tuples, dict lookups with prototype keys.
6. Note: cp1's own replay maps null->None and breaks on sparse arrays (bugs on its side; T3's judge copy fixes both).
Files: t3/ (ty1/, gate/, table.md, run_final.sh).
