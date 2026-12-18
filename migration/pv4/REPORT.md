# PV4: tighter proofs (2026-11-28)
- 70 typed functions: 57 PROVEN (55 z3+cvc5 or no solver goal, 2 z3 only), 2 BOUNDED, 0 REFUTED, 11 UNKNOWN. Public API 5/11 PROVEN.
- cvc5 re-checked 359 goals: 0 disagreement. 1 lemma has a DRAT certificate.
- FALSE PROOF found and fixed: callee summaries used without checking callee text (planted bug in suncalc toDaysTT came out PROVEN). Fix: text hash per summary.
- OPEN gap: error message text is not compared (checkHeader message plant PROVEN).
- Plants: 141 on 43 proven functions -> 107 REFUTED, 19 UNKNOWN, 15 passed; 14 of those 15 are truly equivalent mutants (checked by hand), 1 = message gap.
- Primitives now checked: floor/ceil/trunc/round PROVEN; clamp_idx PROVEN; asin + kernel_sin/cos validated vs V8 source; string helpers and 3 regexes exhaustive-bounded. Still assumed: sin, cos, tan, atan, atan2, pow, number-to-text, lifter/models (model check 5521 cases, 0 disagree).
Files: TRUST.md, data4/pv4_table.md.

## Note
Main overwrote the helper's own REPORT.md by mistake. The full per-function table is in data4/pv4_table.md, the trusted base in TRUST.md. Key extra details from the helper's hand-back:
- UNKNOWN 11: word-wrap trimTabAndSpaces (split unsupported JS side); content-type parameterValue; range-parser parsePos (17/17 goals timeout, likely encoding); fast-diff diff_commonPrefix, diff_commonSuffix (timeout), diff_commonOverlap_ (time limit); ngeohash decode_bbox_int, decode_int, neighbor_int (timeout), bboxes_int (unsupported Rust atom `[`); percentile validateInput (no reason recorded).
- PROVEN-1 (z3 only): content-type isTokenValid, unescapeQuotedPairs (PV4 re-run timed out under CPU load).
- 51 of 57 proofs have no solver goal (same term both sides): they rest on lifter + printer + primitives.
- Model check "0/200" in the table = all 200 skipped (uninterpreted functions), not disagreements.
- 14 proven functions not planted this round (identity, stripWithoutWhitespace, defaultStringLength, serialize, azimuth, getPosition, solarTransit, civilMidnight, moonCoords, getMoonPosition, getMoonIllumination, moonHeight, refineMoonCross, moonHourAngle).
- sin/cos huge-argument path (|x| > 2^19*pi/2) outside any validation; acos 1 of 10 path pairs UNKNOWN at 300 s.
- Evidence of the false proof: data4/run_pl4_before_hashfix.log.
