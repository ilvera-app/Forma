time: 2026-11-24T10:37:33.847Z
source: agent-a92c958f79c96cb85.jsonl
(helper output, saved verbatim; not owner text)

INNOVATION helper report: E74-E78 done and logged in model/innov/LOG.md (one line each; scripts e74..e78.ts, summ74.py, outputs in model/innov/t/e74_*.jsonl etc.). Checked numbers only. E76 is partial.

NEW LOG LINES (short form)
- E74 INTEGRATION (fresh sample): 450 parents from the 5 held-out files. 90 per file, every 9th eligible parent at offset 4. The 602 parents of E60 and E67 are excluded. Graphs may recur, parents are new. All weights were fixed before the run: size prior 0.6, binders with pool-only source, zoom depth 3, 5 generic laws. 16 on/off combinations were run, each with a wrong-wish control (wishes rotated 7 rows).
  - G3 base: 343/450 = 76.2%, 566 checks per parent.
  - Alone, true gain minus control gain: size prior +10 (no oracle; checks 566->521), laws +2 (control 0), zoom +16 (true +42, control +26), binders +7 (true +11, control +4).
  - All together: 403/450 = 89.6%. The wrong-wish control reaches 384. Clean gain is about +29 (+6.4 pts, to about 82.7%). Checks 632 per parent (+12%).
  - The gains nearly add up: singles sum to 35 versus 29 together. Overlap is about 6: size prior with zoom 4, size prior with binders 2, laws with zoom 1.
  - 47 parents stay unsolved: budget-only 12, list child without sub-concepts 8, fold binder 8, record child 5, let 3.
  - Binder closes count only if not overfit and the fold-as-item passes the all-rows fold check.
- E75 REAL graphs: model/real2 merged has only 51 parents with children (all train, 0 held-out, 13 graphs). 45 were usable, 6 crashed or had no item. G3 base 30/45 = 66.7% (toy 76.2%). Zoom +3 clean, binders 0, laws 0. The size prior ALONE costs -3 (27/45), so it is a toy-vocabulary prior, not a law. All together 32/45 against control 30, so +2 clean. The sample is tiny and shallow (and/or/eq/if/lt), so it is not a share.
- E76 FOLD SOURCE as own concept: PARTIAL. 19 of 40 targets ran; I stopped the rest because single parents took 1-4+ min. 15 of the 19 contain a fold miss.
  - The source was solved first by zoom in only 3 cases. In all 3 the fold body still did not fit (0 closes, control 0).
  - 7 sources have no sub-concepts and 5 are plain pool variables.
  - The blocker is the fold BODY (size 6-10, past the size-6 generator), not the source. This is negative on only 3 usable cases. Learned fold states (m15) are the right place for the body.
- E77 LEAF ZOOM, children without sub-concepts, on the 15 noitem parents of E74: 8 close, control 6. 6 of the 8 are the EMPTY LIST constant, which the slot lists never contain; the control cannot separate that case because a rotated constant is the same constant. Only 2 are real non-constant closes, and one of those (a fold child solved by a size-5 body where the true size is 24) is probably an overfit. Record children stay open at size 6.
- E78 EMPTY-LIST SWITCH, the E77 finding run as a real switch on the E74 sample: +5 of 107 unsolved parents (+1.1 pts), no oracle. The 70 solved parents sampled are unchanged (checks 6212 -> 6212). With the size prior, 16 closed against 11 for the size prior alone. Overlap with zoom was not measured.

TOP 3
1. The integrated stack gives about +6.4 pts clean on fresh toy parents (76.2% to about 82.7%; raw 89.6% includes about 31 parents that wrong wishes also close). The parts almost add up. Zoom and binder wishes are oracle child tables, so only the true-minus-control difference counts.
2. Two cheap changes need no oracle: the size prior (+10, fewer checks) and the empty-list candidate (+5, no harm). Together they closed 16 of 107 unsolved. The size prior hurts on real graphs (-3), so it should be switched per domain or learned. I would not hard-code it.
3. Real graphs are not yet a test of the toy gains: 45 shallow parents, G3 67%, zoom +3 clean. The remaining toy walls are fold BODIES (size 6-10), record children, list children, and the 12 budget-only misses. Another sample from the same graphs would not tell more. These walls need bigger bodies (m15 learned fold states) and deeper real concepts.

CAVEATS
- The 450-parent sample comes from the same 5 held-out files as E60/E67. Graphs overlap, parents do not.
- All "solved" means exact on the table rows, not proven.
- The control closes many parents by chance on small tables (31 of 107 in E74).
- Only my own processes were stopped. Other node processes on the machine were left alone.
