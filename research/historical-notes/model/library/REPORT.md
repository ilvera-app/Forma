# M6: the concept library (THE MODEL, knowledge in compact non-text form) (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session read out/library_final.json (48 concepts) and out/use_final.json (tile coverage 0.419, concept coverage 0.221, 664 of 665 matches verified): match.)

## Summary
1. 48 library concepts found on TRAIN graphs only, by MEANING (same behaviour on aimed probes, up to renaming; constants become parameters), not by text.
2. Held-out: 41.9% of operation nodes lie inside a verified library concept; graphs 14.8% smaller. Meaning beats text matching (41.9% vs 30.7%).
3. Mostly on toy programs; repo functions 1-4%, real functions 14% (tiny, few held-out repos).
4. 97 LAWS accepted (same-meaning, "A then B = C", inverse, associative, commute); 31 of 48 concepts have a law. 206/206 planted false laws rejected; Lean accepted 0 of 91 false ones.
5. Only 5 laws PROVEN in Lean (2 concepts): the Lean subset lacks records/lengths/map. The rest are tested.
6. Examples: "join three lists" (associative, prefix law), "tag every item" (same length), "multiply with one negated input" (proven: mul(a,neg b) = mul(neg a, b)).
7. Pass lines: D1 D2 L1 L2 U1-U5 PASS; D3 (wrong-merge control not built), L3 (>= 5 proven: got 2), U6 (laws help prove cuts: not measured) FAIL.
8. Limits: toy/repo structure from the generator (not discovery on real code); concepts are 2-5 operations.

## Files (model/library/)
LIBRARY_FORMAT.md, PASS_LINES.md, lib.ts, frags.ts, libmatch.ts, verify.ts, discover.ts, laws.ts, use.ts, run_all.sh, out/, lean/. `sh run_all.sh` (about 30 min).
