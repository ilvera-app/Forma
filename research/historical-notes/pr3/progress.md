# PR3 progress (one line per bucket)

| bucket | expected | got | plants | new trusted items |
|---|---|---|---|---|
| B1 prover time limits (13) + string-observer abstraction (pv_abs) | +2 to +5 | +1 (fast-diff diff_commonPrefix). Others still timeout / time limit / BOUNDED: content-type parameterValue, unescapeQuotedPairs (1 of 2 goals), isTypeValid (BOUNDED); fast-diff commonSuffix, commonOverlap_; range-parser parsePos (not lockstep: clippy's range form exits early on NaN); ngeohash 4 (encode_int timeout at 1500 s; run stopped); suncalc getSetJ, refineMoonCross | commonPrefix: 4 pv4 plants: 2 REFUTED, 2 UNKNOWN; 3 hand: 2 REFUTED, 1 UNKNOWN | B1 pv_abs (sound by construction + random check) |
| B2 printer: Boolean(x), replaceAll(/g, str) + regex-replace model | +1 to +2 | +1 (strip-json-comments stripWithWhitespace); isEscaped UNKNOWN (1 goal timeout, retried later) | 3 hand: all REFUTED; pv4 plants: 2 REFUTED | B2a, B2b |
| B3 Nul<str> result, try-closure shape, URI functions | +2 | +2 (querystringify decode, encode) | 4 hand: 2 REFUTED, 2 UNKNOWN; pv4 plants: 4 UNKNOWN | B3a-B3c |
| B4 replace with a proven callback, regex constants, one rx_test name | +1 | +1 (jsonpointer untilde) | 4 hand: 4 UNKNOWN (never PROVEN); pv4 plants UNKNOWN | B4, B4b, B4c |
| B5 cross-file literal import (printer + prover) | +1 | +1 (compare-versions validate) | 3 hand: 1 REFUTED, 2 UNKNOWN; pv4 plants: 1 REFUTED, 1 UNKNOWN | B5, B5a |
| B6 printed helpers parseFloat / replace(str,str) (sha-locked models) | +1 | +1 (tinyduration parseNum) | 3 hand: 2 REFUTED, 1 UNKNOWN (changed helper is not modelled); pv4 plants: 1 REFUTED, 3 UNKNOWN | B6 |
| B7 call-site specialisation (Date fn called with a number) | +0 to +2 | typed: suncalc solarDayTransit, moonTransit; proofs: solarDayTransit needed `match` (B9, retry in full run), moonTransit time limit | - | (printer rule) |
| B8 num.toString(radix) helper (V8 port), toUpperCase/LowerCase models | +1 | +1 (jsesc hexadecimal) | 3 hand: 2 REFUTED, 1 UNKNOWN; pv4 plants: 4 UNKNOWN (all fell in the sha-locked helper) | B8 |
| FULL RUN all1 (bash e2e/migrate.sh all, 20:45) | - | OFFICIAL PROVEN 57 -> 65 of 181; typed 82 -> 89; gate pass 110; all crates build; crate tests 0 fail | no planted bug PROVEN in any check (hand.log, plants1-4.log) | - |
