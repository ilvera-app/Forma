# T2: exact translator + more typed Rust (2026-11-27)
(Written by a helper agent; saved by the main session.)
## Summary
1. SCORE 1 (plain translator): 167 of 168 printed functions exact (was 151); 5 root causes fixed (missing asin/acos, libm sin/cos/tan for huge args, Date string parsing, atan2 special case, hidden state in recordings). 13 not printed (leb128 needs bn.js/Pipe; parse-link-header 3); suncalc getTimes still 10/400 off.
2. SCORE 2 (typed Rust, no dynamic value): 39 -> 61 of 181 (1.56x; 2x not reached); 38 solid; 30 clippy-clean.
3. New: bit-exact fdlibm sin/cos/tan/asin/acos/atan/atan2 (60,000 args vs node), a JS Date struct, an exact JS regex engine (test/match/replace/split); suncalc 3 -> 22 typed.
4. Not done: unions/enums, closures, new of other types, try/catch.
5. New competitor-style checks ran on 27 of 61: 0 refuted (34 unchecked).
