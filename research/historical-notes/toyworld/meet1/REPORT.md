# meet1: build from both ends (quick signal, 2026-11-23 evening)
(Written by a helper agent; saved by the main session. Main session re-ran `node sm.mjs _q`: matches.)

## Summary
1. Bottom-up side grows pieces up to 10 nodes, one per value table on the wish rows, indexed by table fingerprint; an open top-down sub-wish with the same table is closed by lookup (then all normal checks).
2. QUICK SIGNAL: big 10: base 2, meet 1; mid 10: base 4, meet 3. 0 WRONG everywhere. Full run skipped by the 10-minute rule.
3. Every meet was a SMALL piece (size 2-5); no 8-12 node piece ever matched a sub-wish.
4. Costs: bank build 3.0 s vs 0.4 s per big program; memory 467 -> 684 MB.
5. Reading: the open sub-wishes in big programs are NOT "a value table of a small term of the inputs": they carry condition rows or need map/lcat/filter pieces. The two ends do not meet.
6. Verdict: dead as built (10 programs, noise +-2). Took about 12 minutes: the quick-signal rule worked.

## Files (toyworld/meet1/)
gen.ts (meet flag), run.ts, configs/meet.json, configs/basee.json, sig.sh, sm.mjs, results/.
