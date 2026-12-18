# loop3fix: aimed float-edge questions in the loop's own checker (2026-11-24 night)
(Written by a helper agent; saved by the main session. Main session recounted out/F45_*.jsonl: e164 77/164 built, 0 WRONG; big40 22/40, 0 WRONG.)
- Fix: the loop's OWN question generator (never the judge's inputs) also asks at 2-ulp neighbours, tiny magnitudes around 0 (1e-300 .. 1e-5 incl. 1e-16 scale) and +-c(1 +- tiny) around each constant, crossed with other inputs; scale probes extended.
- e164: 77/164 (47%) built, 0 WRONG (loop3: 74 with 1 WRONG). big40: 22/40, 0 WRONG.
- Caveat: fixes the known family (tiny values next to a constant); testing does not prove no other float family exists. One run each.
Files: model/loop3fix/ (t1/edgegen.ts, common.ts, loop.ts, run_fix.sh, out/).
