# SQ1: call-sequence checker, JS original vs our Rust crates
Saved by main. PASS (both lines in PASS_LINES.md). jsonpointer original bug reproduced by main in node: set({a:1},'',5) -> {"a":1,"undefined":5}.
5,390 sequences, 55,718 steps compared over 18 libraries. 300 sequences over PROVEN functions: 0 differences.
NEW: jsonpointer set port bug (Rust throws on index >= 2^31; JS fine); jsonpointer original bug (empty pointer writes key "undefined"; its length check can never fire); suncalc addTime+getTimes local-time vs UTC date key (junk input, needs 2 calls).
Known again: minimist prototype, querystringify constructor, shell-quote quote(["*"]) round trip.
Limits: ngeohash encode/decode round trip not wired; PROVEN sample small; codec drops huge sparse arrays.
Files: sq1/lib.mjs, run.mjs, contracts*.mjs, selftest.mjs, rust/, snap/, out/.
