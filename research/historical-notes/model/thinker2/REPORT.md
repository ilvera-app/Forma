# M8 thinker2: the thinker on 12x data, made to carry the loop (2026-11-24 early morning)
(Written by a helper agent; saved by the main session. Main session recounted the raw big40 files: learned-only M8L 10/40, combined M8C 19/40, fallback M8F 19/40, all 0 WRONG.
NOTE: out/final_summary_M8_LC.txt labels its rows "learned-only" but shows the FALLBACK numbers (it uses the hand inverse 10 times): a label bug in that file; trust the raw counts.)

## Summary
1. Thinker v2 retrained on old + 134k new concepts. On the NEW held-out data CUT 64.0% vs thinker1 37.8% (+26). Child statements F1 82.0%, REALISE 91.2%.
2. On the old held-out set CUT 63.9 -> 67.0% (pass line 70%: FAIL).
3. Learning curve at this model size: 62.6 / 65.0 / 65.4% (10 / 30 / 100%): flattens (30 -> 100% only +0.4). At d=64 the MODEL SIZE (or the data kind) is now the limit, not data amount.
4. REUSE top-1 callee 81.5% (v1 71%), still under 90% precision at useful recall.
5. Proposal source (thinker op + mined shapes + generative head): >= 1 composing cut in the first 20 for 74.7% of held-out items.
6. LOOP big 40 at 45 s: LEARNED ONLY (hand search off) 10/40; combined 19/40 (loop3 with hand cuts 22). 0 WRONG everywhere (~320 runs).
7. Most learned-only builds come from the realiser on the whole concept (8 of 10); only 2 used a learned cut. Learned cuts cover no map/filter/fold/let/records-in-head: that is the main reason big programs stay out of reach.
8. In the loop the thinker sees TABLES only (no statements mined for the root), which costs ~5 points of CUT.
9. Pass lines: Q3 Q4 Q5 Q7 L1 PASS; Q1 Q2 Q6 L2 L3 L4 L5 FAIL.

## Files (model/thinker2/)
PASS_LINES.md, feats2.py, net2.py, model2.py, train2.py, eval2.py, serve2.py, mklib.ts, cache/lib.json, runs/, loop/ (loop.ts LEARNED=1, learned.ts, sumM8.ts, out/).
